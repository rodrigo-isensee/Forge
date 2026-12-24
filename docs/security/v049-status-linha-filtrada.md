---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-status-linha-filtrada
commit: c06808bdaf4bbb43cfec495d4d425f484a3fc41b
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (E1.3517, PR 1688, primeira rodada)

Gatilhos: nenhum da lista da R-SEGURANCA (`bin/forge-status` não é caminho protegido); revisão pedida pelo brief: texto do repositório impresso no terminal do dono.

- ci: c06808bdaf4bbb43cfec495d4d425f484a3fc41b verde (suíte 10/10, instalação, verificações longas, mutação da spec do diff, catraca). Só `bateria (espera parecer)` fica pendente, à espera dos pareceres.

Lido: o diff inteiro contra 1976c763d (4 arquivos) e `bin/forge-status` inteiro, com todas as saídas dele.

## Veredito
Afrouxamento real: não. A classe de `sem_controle` só cresce (U+2028 e U+2029), o filtro passa de um campo para a linha inteira, nenhum teste nem spec de mutante anterior muda. O achado A1 do parecer `v049-status-sem-controle-bidi` está fechado.

## Algum campo de arquivo ainda chega ao terminal sem filtro?
Não. As saídas do programa, uma a uma:
- Modo padrão (`bin/forge-status:78-79`): nome do arquivo, seção do quadro, número do PR, hora e frase passam juntos pelo filtro. As linhas `+<k>` e "nenhum pedido em curso" (`:81-82`) não levam texto de arquivo.
- `--maquina`: a linha de cada projeto é filtrada inteira (`:123`); as linhas `máquina:` (`:156-159`) só levam medidas, contagens e texto fixo.
- `--agentes`: a linha de registro ilegível (`:193`) e todas as demais (`:194`) são filtradas; a de fora de projeto (`:173`) é fixa.

Sonda local no head, em pasta temporária, um caractere por vez, em cada um dos três campos de texto livre (nome, seção, frase): U+0001 a U+001F, U+007F a U+009F, U+200B a U+200F, U+2028 a U+202E e U+2066 a U+2069. Nenhum saiu cru e a saída teve sempre uma linha só. Os modos `--maquina` e `--agentes` foram conferidos por leitura, não por sonda. Os 16 testes de `tests/test_forge_status.py` passam aqui.

## Achados
- A1 (recomendado) bin/forge-status:54 · não explorável: U+061C, U+00AD, U+2060 a U+2064, U+206A, U+FEFF e a faixa U+E0000 seguem fora da classe e saem crus. São invisíveis ou marcas, sem sequência de terminal, sobrescrita de direção nem quebra de linha. Já dito no PR 1627 (A2); cartão.
- A2 (recomendado) bin/forge-status:216 · fora do delta (G1.2): cartão. Um nome de pedido com byte fora de UTF-8 derruba o programa: sai com 1 e sem linha nenhuma, contra a promessa de sair sempre com 0 (:24). O mesmo com `cwd` que não é texto ou traz U+0000. Nada cru chega ao terminal.

## Sondas

## Detalhe dos achados
**A1 · informativa.** Sonda: os caracteres citados no nome, na seção e na frase; os oito testados (U+00AD, U+061C, U+2060, U+2061, U+2064, U+206A, U+FEFF, U+E0041) aparecem na saída. O U+061C só reordena números e neutros vizinhos. Correção mínima: somar `\u00ad\u061c\u2060-\u2064\u206a-\u206f\ufeff\U000e0000-\U000e007f` à classe e ao teste. Esforço P. Dono: `tech-lead`.

**A2 · baixa, só disponibilidade.** Já existia na base, e o autor declarou no PR o caso do nome do arquivo. Caminho: um contribuidor põe em `docs/pedidos/` um arquivo com byte inválido no nome, e a linha de status do dono some; não há execução nem vazamento, e a mensagem de erro sai escapada. Obtido na sonda: saída vazia, código 1, `UnicodeEncodeError`; com o `cwd` em lista ou com U+0000, `TypeError` e `ValueError`. Correção mínima: trocar o que não codifica antes do `print` (`:216`) e tratar pasta inválida como a `--raiz`, com teste dos dois. Esforço P. Dono: `tech-lead`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura, os testes do arquivo e a sonda local, sem rede. Sem segredo nem dependência no diff, por isso não rodei a varredura de segredos nem a de dependências.
