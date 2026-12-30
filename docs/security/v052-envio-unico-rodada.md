---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-rodada
commit: ad843b17c0460349a3cf1cf15af5cf956c87bb06
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, envio único por rodada, volta 1 (E900.1328, PR 2032)

**Veredito:** aprovado para a `develop`. Nenhum bloqueante; uma recomendação não explorável.

- afrouxamento real: não. O envio deixa de pedir de novo só o parecer que o critério do merge já aceita, e esse critério não mudou; o risco que sobra é um envio a mais, nunca um merge a mais.

Gatilhos: controles do Forge (`bin/forge-check` e `bin/forge-enviar-pareceres`).

- ci: ad843b17c0460349a3cf1cf15af5cf956c87bb06 verde

## Achados
- A1 (recomendado) bin/forge-enviar-pareceres:97 · não explorável: a mudança local que o git foi mandado ignorar não é vista pela conferência do herdado; quem faz isso já pode enviar à mão, a mudança não sobe e o merge confere de novo. Correção: comparar também o sha256 do arquivo da árvore

## Sondas

## Detalhe dos achados
- **A1:** reproduzido em pasta descartável, severidade informativa, esforço P, dono: autor do item. O `diff-index` confia na marca local do git, e o `parecer delta` lê o arquivo da árvore. Exige ação deliberada na própria cópia de quem envia, sem ganho sobre o que essa pessoa já pode fazer.

## O que foi conferido
Delta lido: `forge-check parecer delta` desde 77dbcff253ae0f5eb7eaea2a137202cdc8a9b6d4. A rodada anterior não tinha achados. O merge da `develop` na branch entrou sem conflito resolvido à mão.

- **Parecer herdado (`bin/forge-enviar-pareceres:90-101`):** conta só o texto cujo sha256 é o do status conferido, igual ao documento no head e com o delta em `revalida: não`. O controle (herdado válido) enviou uma vez. Foram recusados, sem envio: domínio mudado, reprovado, reprovado mais novo, aprovado mais novo com outro texto, comentário editado, comentário de outra conta, status de outra conta, comentário de outro PR, troca só no índice, documento apagado e documento trocado por link.
- **Falha do delta:** a linha `revalida: não` só sai no fim da leitura que deu certo; na falha ela não existe, e o parecer segue faltando. O conteúdo do diff não a imita, porque cada linha dele leva prefixo.
- **Leitura para a mensagem (`bin/forge-check:5248`):** o caminho é resolvido antes, com os links, e fora da raiz nada se lê. Caminho absoluto, `..`, link de arquivo, link de pasta e link no lugar do parecer não mostraram nada do arquivo de fora; fila, link em laço, pasta e arquivo ausente recusaram sem travar. Dentro da raiz, a mensagem mostra só `pedido` e `tipo`, sem caractere de controle.
- **Byte inválido no parecer:** agora é trocado na leitura em vez de interromper; o texto lido ainda precisa ter o sha256 da autoria registrada.
- **Critério do merge:** no diff do PR contra a base, `veredito_do_parecer`, `revalida_do_parecer`, `vigentes` e o código do `forge-check pr` não mudaram.

## CI e testes
No head revisado, a suíte, a bateria, a instalação, a conferência da catraca e a mutação das specs do diff terminaram verdes; pendentes só o rótulo da catraca e este parecer. Aqui rodaram `tests/test_pareceres_envio_unico.py` (42 testes), 5 testes do publicar e as sondas próprias, sem rede, todos verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais; não rodei varredura de segredo nem de análise estática nesta revisão.
