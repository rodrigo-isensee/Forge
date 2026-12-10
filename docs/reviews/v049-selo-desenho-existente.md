---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selo-desenho-existente
commit: e9e604612bc8d7ded65545d7682cc6e09c34b301
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049 (selo do desenho existente, E1.1324)

Escopo: PR 1382, `6fd94d03...e9e60461`, 4 commits; código em `bin/forge-check` (+65, dentro do teto H1 de 150), `bin/forge-testes` (+1 no mapa), teste novo, 19 mutantes declarados em 3 specs e fragmento de changelog.

- ci: e9e604612bc8d7ded65545d7682cc6e09c34b301 verde
- run 48543457687 (headSha conferido): suíte 10/10, instalação, catraca (conferência) e verificações longas verdes; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam o parecer e o rótulo
- mutação: não rerrodada (brief: a oficial está no log citado pelo autor; PR declara `forge-mutante --cobertura` sem pendência)

## Achados
- A1 (recomendado) bin/forge-check:10474 · `desenho_do_entregar` só tira os prefixos de `RAIZES_DE_BRIEF`: o Entregar com o caminho absoluto da cópia (`~/.forge-contrib/wt/<c>/docs/arquitetura/x.md` ou `<raiz>/docs/...`) dá None e a premissa não roda (sondado). Normalizar também contra a raiz e a cópia principal.
- A2 (recomendado) bin/forge-check:10506 · `lidos` lê até 400 arquivos por pasta e raiz antes de saber se há cartão; com `ids` vazio (etapa sem ID do quadro) a leitura é inútil. Sair cedo com `if not ids: return saida` depois de `cartoes_do_cobre`.

## Sondas

## Parecer
Aprovado. Faz o que o P1a do desenho E1.1265 pede (E1.1274): IDs só da etapa do `Cobre:` no pedido e só os do quadro, casamento por palavra inteira, o próprio desenho fora, dispensa pelo nome só no `## Ler` e no `## Entregar`, leitura por `_ler_regular` (sem link, só regular, com teto) e tetos com aviso. Só aperta o selo; nada afrouxa (`R-CONFORMIDADE`). Reaproveita `caminhos_do_entregar`, `cartoes_conhecidos`, `_ler_regular` e o parse de `Cobre:` já usado no módulo, sem mecanismo duplicado; o PR traz "Por que o existente não basta", medida e critério de reversão (`R-DECISAO`).

Guardas: cada linha de guarda do diff tem mutante declarado (`tests/mutantes/v049-selar-desenho-existente.json`, `-2.json`, `-3.json`, no máximo 8 por arquivo) e teste de comportamento do ramo de falha; o fim a fim chama o `brief selar` com ambiente limpo e `python -I`, e cobre FIFO e link para `/dev/zero` na pasta. Os testes T3 (espião de `_ler_regular`) e a conversão de exceção em falha fecham os mutantes que sobreviviam por caminho paralelo. Commits limpos, Conventional Commits em português, um propósito cada.

A1 e A2 são recomendados (sem requisito violado: a docstring delimita o caminho aceito; o custo de A2 é de leitura local no selo) e viram cartão depois do merge.
