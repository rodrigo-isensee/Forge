---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: e8bff49d47dd85fb8c47b336eb9b43c057c41eb3
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2163, PR 1447, revalidação da volta 3)

Gatilhos: CI/workflow (lista das specs e agregador do check exigido), controle do Forge (guarda F6 `partir_o_ci`/`quem_roda_o_mutante`, spec v046 dos mutantes do CI).

Delta lido (`forge-check parecer delta`, 26ca0adb..e8bff49d): nenhum arquivo do domínio; relido por ser controle do Forge marcado fora do domínio, `tests/test_suite_partes.py` (`partir_o_ci` com o split e a leitura do id da correção mínima do A4; S7 a S9 no subTest da F6). O resto do intervalo são pareceres.

- ci: e8bff49d47dd85fb8c47b336eb9b43c057c41eb3 (head do PR) verde: todos os checks em pass ou skipping, `mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)` em pass; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 1 (A4). Veredito: reprovado (A4: S7 a S9 fechados, mas a dimensão "forma da linha do id" segue aberta por S10 e S11).

Estado dos anteriores:
- A1, A2, A3: corrigidos (rodadas anteriores; sem mudança no delta).
- A4: corrigido em parte, de novo. `tests/test_suite_partes.py:580-581` aplicam a correção mínima que eu pedi, e S7 a S9 dão ['mutacao', 'mutacao2'] (subTest de `:816-823`; `FiacaoDoCI` e `tests.test_ci_mutacao_job` rodados no head, 31 testes, OK; o ci.yml real segue com os 16 jobs). A falha é da minha correção mínima: ela ainda enumerava, porque o bloco partido cujo id o `re.match` não lê é descartado em silêncio (`:582`, `if achado:` sem `else`). A chave complexa (`? mutacao2` / `: ...`) e a chave entre aspas duplas com escape (`"mut\x61cao2"`, que vira `mutacao2`) são YAML válido (`yaml.safe_load` lista o job com o mutante) e somem da F6 (S10, S11).

## Achados
- A4 (bloqueante) tests/test_suite_partes.py:582 · o bloco partido sem id lido é descartado em silêncio: a chave complexa `? mutacao2` e a aspas com escape `"mut\x61cao2":` são YAML válido, rodam o forge-mutante e somem de quem_roda_o_mutante (S10, S11); falhar fechado, não ler mais formas.

## Sondas
- S10 · ci.yml com `  ? mutacao2` / `  : runs-on: ubuntu-26.04` / `    steps:` / `      - run: bin/forge-mutante tests/mutantes/*.json` antes de `  agregador:`, lido por `quem_roda_o_mutante` · espera: o job novo listado · obtido: ['mutacao']
- S11 · o mesmo com a linha do id `  "mut\x61cao2":` e corpo de bloco (runs-on, steps, o passo do forge-mutante) · espera: o job novo listado · obtido: ['mutacao']

## Detalhe do A4
Caminho e ganho iguais aos das rodadas anteriores (job de mutação fora do job declarado, sem segredo; severidade baixa). Correção mínima (conferida localmente no head: o ci.yml real dá os mesmos 16 jobs, e o único bloco sem id nele é o vazio do começo; S10 e S11 passam a listar o job): em `partir_o_ci`, o bloco sem id que não é vazio nem só comentário entra com nome sentinela em vez de sumir, por exemplo `elif bloco.strip() and not bloco.lstrip().startswith("#"): jobs[f"<sem id {i}>"] = bloco` (com `enumerate` no laço), e o subTest da F6 ganha S10 e S11 esperando que `quem_roda_o_mutante` devolva dois nomes, o segundo começando por `<sem id`. Isso fecha a dimensão por construção: qualquer forma da linha do id, lida ou não, fica visível à F6. Esforço P. Dono: autor do PR (teste de controle) ou qa-engineer.

## Cartão (fora do delta, G1.2)
Dimensão nova da matriz da F6, não tocada no delta: indireção por âncora e alias no conteúdo do job. Com `    steps: &passos` no `mutacao` e `    steps: *passos` num `mutacao2`, o `yaml.safe_load` dá o mutante nos dois jobs e `quem_roda_o_mutante` lista só ['mutacao'], porque a busca é por texto. Não provei que o carregador do CI aceita a forma, então fica como cartão, não bloqueante. Proposta: a F6 recusa alias (`*`) em valor dentro de `jobs:` ou resolve a árvore antes de buscar. Dono: qa-engineer.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: `forge-check parecer delta`, sondas locais (`partir_o_ci`/`quem_roda_o_mutante` com o ci.yml alterado, conferidas contra `yaml.safe_load`), `FiacaoDoCI` e `tests.test_ci_mutacao_job` no head, `gh pr checks`. Ausentes no PATH (lacuna, R-CUSTO): zizmor, actionlint, gitleaks.
