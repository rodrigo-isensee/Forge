---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-extra-marketplaces
commit: cf17fe76029709cf25e4d4d5fc1346dc0dd9472c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049 (E1.2546), PR 1562, forge atualizar com extraKnownMarketplaces.forge de outra fonte

Escopo: o diff `4ca93c96...cf17fe76` (bin/forge-atualizar, tests/test_atualizar.py, tests/test_forge_atualizar_extra_marketplaces.py, tests/mutantes/v049-atualizar-extra-marketplaces.json, changelog.d/).

## Achados
- A1 (recomendado) bin/forge-atualizar:144 · Sonda real (CLI 2.1.348, HOME temporário): o `add <url>#v0.49.8 --scope user` grava a entrada git+ref no settings do usuário e o `add #v0.49.9` seguinte é recusado. Toda atualização depois da 1.ª para aqui; cartão: o forge atualizar trocar a ref da entrada que ele mesmo gravou.
- A2 (recomendado) bin/forge-atualizar:326 · O `forge atualizar --fixar` (fixar_somente) não passa pela nova parada: com a entrada de outra fonte, tenta o `add`, é recusado e reverte. Não avança a develop, mas a mensagem é a genérica; cartão para reusar marketplace_declarada ali.

## Parecer
Aprovado. O item faz o que a etapa pede: `marketplace_declarada` lê o settings do usuário e a configuração gerenciada (arquivo e pasta `.d`), compara source, url com `.git` e ref exatos, e `main` para antes da develop e do plugin (bin/forge-atualizar:383), com os dois caminhos e a marca da gerenciada. Conferi na CLI real que a normalização bate: `add https://github.com/<dono>/Forge#v0.49.8` grava `url` com `.git` e `ref` `v0.49.8`, e o mesmo `add` repetido passa ("already on disk"), o que sustenta o teste da fonte exata. O ajuste do arnês de tests/test_atualizar.py é coerente: a fonte github saiu do settings do usuário (que agora pararia o fluxo) para a `marketplace list --json` do falso, e por isso o escopo gravado passa a `outro`; os testes que precisam da marketplace ausente apagam a lista. Código de produção: 46 linhas, um comportamento (H1). Funções pequenas, nomes claros; `arquivos_que_declaram` relê o mesmo settings que `fonte_original` lê em forge_versoes, duplicação pequena e aceitável.

A1 não é defeito deste item: a recusa é da CLI e existia antes (o fluxo avançava a develop, tentava e revertia); o item a torna visível e sem efeito colateral. Mas o caminho 2 da mensagem pede edição à mão a cada versão, o que vale cartão próprio.

Testes: rodei `python3 -m unittest tests.test_forge_atualizar_extra_marketplaces` numa cópia limpa: 8 testes, OK. Os 8 mutantes declarados rodaram no CI (`mutação (specs do diff)`, pass). Uma guarda por mutante, cada uma com teste do ramo de falha.

- ci: cf17fe76029709cf25e4d4d5fc1346dc0dd9472c verde
`gh pr checks 1562` no head: suíte 10/10, instalação, mutação, catraca (conferência) e teto de pulados verdes; só `bateria (espera parecer)` pendente.
