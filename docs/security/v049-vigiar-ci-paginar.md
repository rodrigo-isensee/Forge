---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-vigiar-ci-paginar
commit: 057e27a93ec8a529ec29a6441be92c18f5f9067f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (vigiar-ci-paginar, E1.3122; parecer E1.3130)

Diff lido: `095fd8603..057e27a93` (código: `bin/forge-vigiar-ci`, 27 linhas; testes e mutantes). PR 1625.

## Gatilhos
Gatilhos: controle do Forge que decide a espera pelos contextos exigidos antes do merge (fail-open por contexto perdido).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Afrouxamento real: nenhum. A mudança aperta o controle: antes só a 1ª página do ruleset era lida, e um contexto exigido na 2ª página sumia dos exigidos (falha aberta: `fim=verde` sem esperar por ele); agora o ruleset é lido com `--paginate` (`bin/forge-vigiar-ci:79`, `:123`).

Os três ataques do brief, conferidos:
- Resposta que não é lista: a página que não é lista devolve None (`bin/forge-vigiar-ci:99`), e o chamador sai `fim=erro` código 2 (`:124`). Teste: `test_pagina_do_ruleset_quebrada_ou_fora_da_forma_sai_erro_2` (casos objeto, objeto vazio, só um objeto).
- Página forjada ou quebrada: fluxo vazio levanta (`:97`), quebra no meio e lixo depois levantam `ValueError` no decodificador, que cai em `(rc, None)` (`:86`) e vira `fim=erro`. O laço sempre avança (o decodificador consome ao menos um caractere ou levanta): sem laço infinito. Falha de uma página posterior no `gh` dá rc diferente de 0, que já é recusado (`:124`). Mesmo teste acima.
- Contexto exigido perdido: `test_exigido_so_na_2a_pagina_do_ruleset_segura_a_espera` prova que o contexto da 3ª página (com uma vazia no meio) segura a espera até ele rodar.

A proteção clássica (objeto) segue no `json.loads` sem paginação (`:79`, mutante que a força a paginar morre em `test_exige_soma_aos_do_ruleset`). Aninhamento profundo na saída do `gh` levantaria erro de recursão não capturado: a ferramenta cai com código diferente de 0 e sem `fim=verde` (falha fechada), igual ao `json.loads` de antes; a origem é a resposta da API da forja pelo `gh` autenticado, sem caminho de ataque realista. Não é achado.

Mutantes (`tests/mutantes/v049-vigiar-ci-paginar.json`): as sete guardas, incluindo ler só a 1ª página, nunca paginar e aceitar página fora da forma, morrem no job de mutação do CI.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura estática do diff; os dois testes novos de abuso rodados localmente (2 testes, OK). Suíte inteira: CI do PR 1625 no head d2cbfa17 (057e27a9 mais só os pareceres de review e QA em docs/), todos os jobs verdes, mutação e instalação inclusas, fora do agregador que espera este parecer. Varredura de segredos não se aplica (diff sem credencial nem configuração).
