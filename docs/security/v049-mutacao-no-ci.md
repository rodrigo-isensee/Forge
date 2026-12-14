---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: 26ca0adba3a7a407d1e66a36b112f802e1ad1650
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2157, PR 1447, revalidação da volta 2, E1.1941)

Gatilhos: CI/workflow (lista das specs e agregador do check exigido), controle do Forge (guarda F6 `partir_o_ci`/`quem_roda_o_mutante`, spec v046 dos mutantes do CI).

Delta lido (`forge-check parecer delta`, a8be3edf..067c79c4): `.github/workflows/ci.yml` (`if` da `mutacao-lista` com os operandos invertidos, mesmo valor; a lista reprova a spec descartada). Relidos por serem controle do Forge marcados fora do domínio: `tests/test_suite_partes.py` (`partir_o_ci`, F6 com S4 a S6), `tests/test_ci_mutacao_job.py` (A3, `if` e agregador) e `tests/mutantes/v046-ci-lote-e1.json` (dois mutantes novos e três isentas com motivo). Depois de 26ca0adb, só o commit do review (067c79c4).

- ci: 067c79c46b7ff70c0e1a171c8f4d71c845e16cef (head do PR; código igual a 26ca0adb) verde: todos os checks em pass ou skipping, `mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)` em pass; pendente só `bateria (espera parecer)`.

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 1 (A4). Veredito: reprovado (A4 corrigido só em parte: a dimensão "forma da linha do id" segue aberta, provada por S7 a S9 no código do delta).

Estado dos anteriores:
- A1, A2: corrigidos (rodada anterior; sem mudança no delta).
- A3: corrigido. `.github/workflows/ci.yml:828-832` lista `tests/mutantes/**/*.json` e reprova o nome fora do padrão ou em subpasta; sonda local pelo `lista()` do teste: `tests/mutantes/ção.json` (citado pelo git) e `tests/mutantes/a/b/c.json` dão rc 1 com o nome no log; provado por `test_nome_descartado_reprova_em_vez_de_sumir` e pelo mutante do `exit 1` da lista em `tests/mutantes/v046-ci-lote-e1.json`. O `if` invertido é o mesmo valor (o mutante do `if` do job `mutacao`, na mesma spec, e o teste fixam os dois).
- A4: corrigido em parte. `tests/test_suite_partes.py:579-580` passam a aceitar aspas, espaço e comentário depois do `:` (S4 a S6 agora reprovam, provado pelo subTest de `:809-814`), mas a correção enumerou formas em vez de fechar a dimensão: estilo de fluxo (que a correção mínima anterior já pedia), espaço antes do `:` e âncora na linha do id seguem colando o job no bloco do `mutacao` (S7 a S9, todos YAML válido pelo `yaml.safe_load`).

## Achados
- A4 (bloqueante) tests/test_suite_partes.py:579 · o split ainda exige `<id>:` seguido só de espaço/comentário e quebra: `  mutacao2: {runs-on: x, steps: [...]}`, `  mutacao2 :` e `  mutacao2: &m` não abrem bloco e um job que roda o forge-mutante logo após `mutacao` passa na F6 (S7 a S9).

## Sondas
- S7 · ci.yml com `  mutacao2: {runs-on: ubuntu-26.04, steps: [{run: bin/forge-mutante tests/mutantes/x.json}]}` antes de `  agregador:`, lido por `quem_roda_o_mutante` · espera: ['mutacao', 'mutacao2'] · obtido: ['mutacao']
- S8 · o mesmo com a linha do id `  mutacao2 :` e o passo `      - run: bin/forge-mutante tests/mutantes/*.json` · espera: ['mutacao', 'mutacao2'] · obtido: ['mutacao']
- S9 · o mesmo com a linha do id `  mutacao2: &m` · espera: ['mutacao', 'mutacao2'] · obtido: ['mutacao']

## Detalhe do A4
Caminho e ganho iguais aos da rodada anterior (job de mutação fora do job declarado, sem segredo; severidade baixa). Correção mínima (conferida de novo localmente no head: dá o mesmo dicionário de 16 jobs no ci.yml real e devolve ['mutacao', 'mutacao2'] para S4 a S9): fechar a dimensão em vez de listar formas, partindo em toda linha de dois espaços que não seja comentário, `re.split(r"(?m)^(?=  [^\s#])", resto)`, e lendo o id com `re.match(r"  [\"']?([A-Za-z0-9_-]+)[\"']?\s*:", bloco)`; acrescentar S7, S8 e S9 ao subTest de `test_f6_sondas_s2_e_s3_do_1447_o_mutante_fora_do_job_mutacao_reprova`. Esforço P. Dono: autor do PR (teste de controle) ou qa-engineer.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: `forge-check parecer delta`, sondas locais (`quem_roda_o_mutante` com o ci.yml alterado; `lista()` de `tests/test_ci_mutacao_job.py` com nomes de borda), `tests.test_ci_mutacao_job` e `FiacaoDoCI` rodados no head (31 testes, OK), `gh pr checks`. Ausentes no PATH (lacuna, R-CUSTO): zizmor, actionlint, gitleaks.
