---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-arquivos
commit: a24b24b7d580386633e3e4317eba1d40b42c4069
parecer: aprovado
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

Achados da 1ª rodada (resolvidos na revalidação abaixo): A1 (bloqueante) bin/forge-abrir-pr:82, `n.startswith(PARECERES)` aceitava qualquer arquivo nas pastas de parecer (S1); A2 (recomendado) bin/forge-abrir-pr:80, spec de mutante casada por prefixo.

## Achados
- A3 (recomendado) bin/forge-abrir-pr:81 · `(-[^/]+)?` aceita qualquer sufixo, não só `-<n>`: com pedido `v048-abrir-pr`, `tests/mutantes/v048-abrir-pr-arquivos.json` (spec de outro item) passa (sondado). Exigir `(-[0-9]+)?` e somar o caso ao `FORA`. Não é código; vira cartão.

## Sondas
- S1 · `fora_do_brief(fc, "## Entregar\n- x (E1)\n- arquivos: lib.py\n", "melhoria/x", "v048", "docs/devops/run.sh\ndocs/reviews/x.py\ntests/mutantes/v0480-y.json\nbin/z")` · espera: faltas para run.sh, x.py e bin/z · obtido: só `brief: bin/z fora da linha arquivos: do brief`

## Parecer da 1ª rodada (f478aec3)
Reprovado. O comportamento está implementado e coberto por testes e mutantes que morrem, e o CI do head está verde, mas a lista dos sempre aceitos deixa passar arquivo de código sob as pastas de parecer (A1, provado pela S1), o que o brief exclui. Correção pequena: restringir os pareceres a `.md` direto na pasta e acrescentar `docs/devops/x.sh` (ou `.py`) ao `FORA` do teste. O A2 vira cartão depois do merge (`R-REVIEW`).

## Revalidação no head a24b24b7 (E14.481, delta lido)
- delta lido: `forge-check parecer delta docs/reviews/v048-abrir-pr-arquivos.md`, intervalo `f478aec3..a24b24b7`, sem o que veio da base. Commits do autor: 5df50ece (fix) e a24b24b7 (test); o merge f2ebab4c é da `develop` e não foi relido. No domínio: `bin/forge-abrir-pr`, `bin/forge-testes` (uma linha), `changelog.d/v048-abrir-pr-arquivos.md`, `tests/mutantes/v048-abrir-pr-arquivos.json` e `-2.json`, `tests/test_forge_abrir_pr.py`. Critério: o mesmo da 1ª rodada, sem `critério mudou:`.
- ci: a24b24b7d580386633e3e4317eba1d40b42c4069 verde
- Fonte do CI: run 46289879253 no head a24b24b7: suíte 1/5 a 5/5, bateria (passos, python 3.14, verificações longas, pareceres), instalação, catraca e catraca (conferência), árvore já provada e teto de pulados verdes; só `bateria (espera parecer)` pendente, à espera deste parecer.
- Testes do diff, à mão: `python3 -m unittest tests.test_forge_abrir_pr` · 25 testes, OK.
- Mutantes declarados: `bin/forge-mutante tests/mutantes/v048-abrir-pr-arquivos.json tests/mutantes/v048-abrir-pr-arquivos-2.json` · M1 a M8 e N1 a N6 morreram (o N6 morre por erro do teste ao carregar o módulo, que passa a rodar o `main`: discrimina).
- Cobertura das guardas do delta: `bin/forge-mutante --cobertura --base f2ebab4c` · linhas 84, 137, 138, 159, 160, 163 e 190 cobertas, rc 0.
- Tamanho (H1): cerca de 20 linhas de código; um comportamento (o filtro do `--brief`).
- A1 (review), resolvido: os pareceres saem do `startswith` para `docs/(reviews|qa|security|devops)/[^/]+\.md` no mesmo `fullmatch`; `docs/devops/run.sh`, `docs/reviews/x.py` e `docs/security/sub/x.md` entram no `FORA`, e a S1 virou `ForaDoBriefDireto.test_sonda_s1_do_review`, que passa. Sondei também `docs/reviews/a/b.md` e `docs/qa/x.sh`: acusados.
- A2 (review), resolvido como pedido na 1ª rodada (`(-[^/]+)?`): `tests/mutantes/x0-y.json` e `v0480-y.json` acusados. O sufixo livre ainda aceita spec de outro item com o mesmo prefixo e hífen (A3, recomendado).
- A1 e A2 da segurança (cito, sem refazer o parecer dela): `--no-renames` no `git diff`, com teste da renomeação (origem acusada, destino declarado não); `--brief` lido uma vez em bytes e passado ao `selo_do_brief` do `forge-check` (reuso, sem cópia nem segunda leitura), com testes do brief fora de `docs/briefs/` e do mudado depois do selo; sem selo, a falta sai antes de conferir o diff e sem chamar o `gh`.
- `bin/forge-testes`: `test_forge_abrir_pr` no grupo `FORGE_CHECK`, coerente com o teste novo carregar o `bin/forge-check`.
- Guarda do `__main__`: necessária para o teste carregar o módulo; o comentário antigo que justificava a ausência saiu junto.

## Parecer
Aprovado no head a24b24b7. Os dois achados da 1ª rodada estão resolvidos com teste e mutante, o CI do head está verde e os mutantes do delta morrem. O A3 é recomendado e vira cartão depois do merge (`R-REVIEW`).
