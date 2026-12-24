---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-ci-falha-com-motivo
commit: 1cd5be28e49bc5fc8b99bd68aa04cd0e7c952fd2
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, motivo da falha do CI em anotação (E900.69, PR 1734)

**Há afrouxamento real: não.** Nenhum check muda de nome, condição, permissão nem resultado; o que entra é um registro local e uma anotação informativa.

Gatilhos: CI/CD (`.github/`).

- ci: 1cd5be28e49bc5fc8b99bd68aa04cd0e7c952fd2 verde

## Achados
- A1 (recomendado) scripts/anotar-motivo.py:45 · não explorável: nenhum segredo chega impresso a estes registros. A junção da décima anotação corta em 150 antes de limpar; a ordem certa é limpar e depois cortar, como a linha 47 já faz: `fr.limpar(x, 150)`.
- A2 (recomendado) scripts/anotar-motivo.py:40 · não explorável: o título da anotação não decide nada, o check segue o rc. "Só espera o rótulo" é decidido por trecho contido na linha; casar a forma inteira da mensagem de arquivo protegido evita título trocado.

## Sondas

## O que foi conferido
- **Texto que vira comando ou anotação falsa: não.** Toda saída do anotador começa pelo prefixo fixo da linha 48; o texto passa por `limpar` (controle vira espaço), perde o `::` e tem `%`, CR e LF escapados. Rodei dez entradas em brinquedo (quebra de linha, `::`, `%0A`, separador Unicode, sequência de terminal, comando na forma antiga, guarda da spec hostil, entre outras): nenhuma linha saiu fora da forma. O registro bruto do passo já ia para a saída antes deste PR e segue igual.
- **Segredo: não vaza.** Os dois jobs têm só o token de leitura do próprio run, e o de mutação nem o recebe por variável. A catraca não o imprime. O anotador redige as classes conhecidas antes de cortar em 600; a exceção é o A1.
- **Tamanho.** Até 600 por linha, 2000 por anotação e 10 por nível, antes do escape; com 500 violações saíram 10 linhas.
- **Arquivos de controle do runner.** O anotador não escreve em `GITHUB_ENV`, `GITHUB_OUTPUT` nem no resumo. As escritas que já existiam na catraca não mudaram.
- **Passo verde com teste vermelho: não.** Com `pipefail`, o ramo do `||` lê o rc do programa, não o do `tee`, em `.github/workflows/ci.yml:879` e `.github/workflows/catraca.yml:69` e `:82`. `test_guardar_o_registro_nao_muda_o_resultado` roda os blocos de verdade com rc 0, 1 e 2, com e sem registro gravável; passou aqui. O rc 3 (espera) segue pelo mesmo caminho, conferido por leitura.
- **A catraca usa o script da base: sim.** Regras e texto do PR seguem com `CATRACA_DA_BASE`, e o anotador vem de `$RUNNER_TEMP/base`, com o módulo de limpeza ao lado dele, também da base. Se a base não o tem, o passo sai sem rodar nada do PR.
- **Job de mutação.** Ele já rodava código do PR; o anotador do PR ali não ganha acesso novo, e o passo só roda depois da falha, que continua valendo.
- **Permissões.** O diff não toca `permissions:`, gatilho, ação de terceiro nem segredo.
- **Testes do diff.** 10 testes, `OK`; as duas specs de mutação do PR estão verdes no CI.

## Limites
- O passo de anotação da catraca só roda de verdade depois que o anotador estiver na base; neste PR ele sai pelo ramo "base anterior ao anotador".

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, dos workflows, da catraca e do módulo de limpeza; os testes do diff; sondas em pasta de brinquedo com valores falsos; o CI (runs 51639632644 e 51639632825). Os varredores de workflow e de segredos não estão no PATH desta estação: lacuna registrada.
