---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-arquivos
commit: f478aec3916cb2b5f40a3c6cffbb4e4223398475
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.315, PR 1003, 1ª rodada no head f478aec3)

Escopo lido: `git diff 1bc33680..f478aec3` (Base-sha do brief): `bin/forge-abrir-pr`, `tests/test_forge_abrir_pr.py`, `tests/mutantes/v048-abrir-pr-arquivos.json`, `changelog.d/v048-abrir-pr-arquivos.md`, `docs/indice-forge.md`. Item da etapa E14.232 (O2-ABRIR-PR-UNICO, PR3).

## Verificação
- ci: f478aec3916cb2b5f40a3c6cffbb4e4223398475 verde
- Fonte do CI: run 46252118045 `completed success` no head f478aec3 (suíte 1/5 a 5/5, bateria, instalação, catraca). O run 46253255644 é do descendente e9459a88, que só soma `docs/qa/` e `docs/security/`.
- Testes do diff, à mão: `python3 -m unittest tests.test_forge_abrir_pr` · 21 testes, OK (com `TMPDIR` do sandbox; sem ele, `test_fora_de_repositorio_sai_2_sem_gh` falha por ambiente, teste não tocado pelo diff).
- Mutantes declarados: `bin/forge-mutante tests/mutantes/v048-abrir-pr-arquivos.json` · M1 a M8 morreram.
- Cobertura das guardas: `bin/forge-mutante --cobertura --base 1bc33680` · linhas 82, 135 e 156 cobertas.
- Tamanho (H1): cerca de 25 linhas de código em `bin/forge-abrir-pr`, um comportamento; dentro do teto.

## Leitura (checklist)
1. Escopo: com `--brief`, o diff é conferido pelo `escopo_declarado` do `forge-check` (reuso, sem copiar) e a falta sai 1 antes do `gh`; o fragmento vem do próprio `escopo_declarado`. Mas a lista dos aceitos é mais larga que o pedido (A1, A2).
2. Regras: fragmento em `changelog.d/`, índice derivado regerado, `CHANGELOG.md` intocado.
3. Legibilidade: `fora_do_brief` curta e de propósito único; a leitura do brief entra no mesmo `try` do corpo.
7. Testes: 4 novos, por subprocesso com `gh` falso, com casos de borda dos nomes (`tests/test_dir/b.py`, `docs/reviewsx/`, `.md.bak`, spec de outro pedido). Falta caso de código dentro de pasta de parecer.
9. Commits: feat, test e docs coerentes, mais o merge da `develop`.

O parecer de segurança (01c44d27) já acusa a renomeação (`--name-only` sem `--no-renames`) e o `--brief` sem selo; não repito.

## Achados
- A1 (bloqueante) bin/forge-abrir-pr:82 · `n.startswith(PARECERES)` aceita qualquer arquivo em docs/reviews, qa, security e devops: `docs/devops/run.sh` e `docs/reviews/x.py` passam sem acusar (S1), a brecha para esconder código que o brief veda. Aceitar só `<pasta>/<nome>.md` direto na pasta, com teste.
- A2 (recomendado) bin/forge-abrir-pr:80 · `tests/mutantes/{pedido}[^/]*\.json` casa por prefixo: com pedido `v048`, `tests/mutantes/v0480-y.json` passa (S1). Exigir `{pedido}(-[^/]+)?\.json`. Não é código, por isso recomendado.

## Sondas
- S1 · `fora_do_brief(fc, "## Entregar\n- x (E1)\n- arquivos: lib.py\n", "melhoria/x", "v048", "docs/devops/run.sh\ndocs/reviews/x.py\ntests/mutantes/v0480-y.json\nbin/z")` · espera: faltas para run.sh, x.py e bin/z · obtido: só `brief: bin/z fora da linha arquivos: do brief`

## Parecer
Reprovado. O comportamento está implementado e coberto por testes e mutantes que morrem, e o CI do head está verde, mas a lista dos sempre aceitos deixa passar arquivo de código sob as pastas de parecer (A1, provado pela S1), o que o brief exclui. Correção pequena: restringir os pareceres a `.md` direto na pasta e acrescentar `docs/devops/x.sh` (ou `.py`) ao `FORA` do teste. O A2 vira cartão depois do merge (`R-REVIEW`).
