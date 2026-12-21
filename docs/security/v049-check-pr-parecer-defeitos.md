---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-check-pr-parecer-defeitos
commit: bed734e710650a09cb5798e2f7106db1872838e3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049-check-pr-parecer-defeitos (PR 1635, E1.3193)

Gatilhos: controle do Forge (classe C: conferência de parecer e de PR no `bin/forge-check`, que o hook `parecer` e a catraca carregam)

- ci: bed734e710650a09cb5798e2f7106db1872838e3 verde (todos os checks concluídos e verdes no head, fora `bateria (espera parecer)`, que espera este parecer; rótulo `afrouxa-regra` do dono no PR)

## Escopo lido
Diff `1d6dff5b..bed734e7`: `bin/forge-check` (`conferir_documento`, `documentos_do_diff_no_estrito`, `pedido_do_slug`, `fora_do_hook` no `cmd_pr`, aviso do `--previo` e da suíte), `bin/forge-testes`, `tests/apoio_volta_unica.py`, `tests/provas/v0479-corpus-custo.md`, o teste novo `tests/test_forge_check_pr_parecer.py`, `tests/test_forge_check_pr.py`, `tests/test_conferencia_dois_pedidos.py` e as specs de mutantes (inclusive a isenção em `tests/mutantes/v049-check-pr-parecer-defeitos-3.json`).

## Conclusões
- Não aceita parecer de outro pedido: `pedido_do_slug` (`bin/forge-check:2164`) só troca o slug quando ele é o da branch da ref, nenhum parecer leva `pedido: <slug>` e os pareceres com `branch: melhoria/<slug>` levam um pedido só; ambíguo segue o argumento. A escolha seguinte exige parecer da própria branch na branch de trabalho (`bin/forge-check:2441`), então o mapa não dá mais que passar o id à mão. Só a CLI o usa (`pedido_do_pr`); hook e catraca, não. Testes: `SlugViraOPedidoDosPareceres` (ambíguo, outra branch, argumento diferente).
- Não pula o estrito: o diff no estrito (`bin/forge-check:2475`) roda na catraca (passa a branch) e no `pr_da_cli` (`pelo_status`); o hook `parecer` não o roda, sem regressão (antes nenhum caminho o rodava) e, no clone do Forge, o CI é o segundo portão. Diff ilegível reprova (falha fechada, `bin/forge-check:523`). `com_pedido=False` não afrouxa: o `pr` nunca conferia o registro de pedidos.
- `--previo` (`bin/forge-check:2411`, `:2701`): só o pré-voo vira aviso; `pr` sem `--previo`, CI e merge seguem reprovando (`PrevioIgnoraConferidoDeOutroPr.test_sem_previo_segue_reprovando`).
- Injeção de opção pelo `--ref` no `git diff` novo: sonda local com `--ref=--output=<arquivo>` sai rc=1 e não grava arquivo; o `--ref` é do próprio agente local, sem fronteira de confiança cruzada.
- Isenção do mutante em `-3.json`: a guarda duplicada virou a `conferir_documento` única, coberta pelas outras specs do lote; nenhuma guarda some.
- Custo dos hooks +0,461% (`tests/apoio_volta_unica.py`), na alçada de +0,5% do dono; subprocessos iguais. Confere com o review.

## Achados
- A1 (recomendado) bin/forge-check:528 · O filtro texto.startswith("---") difere do ler_frontmatter (que aceita a 1.ª linha com espaço): parecer de outra branch com " ---" e "- Nenhum." no diff passa no pr (0 linhas) e o docs o reprova (1). Use ler_frontmatter(texto)[0] is not None e teste o caso.

## Sondas

## Detalhe dos achados
A1. Evidência: `bin/forge-check:528` contra `bin/forge-check:270` (`ler_frontmatter` usa `linhas[0].strip()`; `documentos()` só filtra `startswith("---")` nas pastas livres, então em `docs/reviews/` e `docs/qa/` o arquivo com espaço antes do `---` é parecer). Sonda local (subclasse de `DocumentoUnicoNoPr`, o caso C3 com um espaço antes do frontmatter): `cmd_pr` deu `[]`, `cmd_docs` deu a linha `achados: ... "- Nenhum."`. Caminho: o agente que grava um parecer fora do formato num arquivo não escolhido pelo `pr` passa o CI do item; o `docs --base main` da leva o pega, como antes do PR (sem regressão, mas o controle novo promete o mesmo veredito do `docs --base`). Severidade baixa (o parecer que aprova é o escolhido, conferido no estrito pelo laço). Correção mínima: trocar o filtro pelo mesmo critério do `ler_frontmatter` e acrescentar o caso ao teste novo; dimensão nova da matriz: linha física do frontmatter (espaço ou tabulação antes do `---`). Esforço P. Dono: autor da branch (E1.3156). Volta e é corrigido antes do merge (`R-SEGURANCA`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Testes rodados na cópia: `tests.test_forge_check_pr_parecer`, `tests.test_ci_item_recusa_nenhum`, `tests.test_conferencia_dois_pedidos`, `tests.test_forge_check_pr_slug` (138 OK); a suíte inteira pelo CI do head. Revisão estática do diff; nenhuma ferramenta externa de varredura usada (o diff não toca dependência, workflow nem segredo).
