# Fixtures libera das branches antigas contra a develop (v048 E14.313)

Base: develop `9d1f3bdd37c5` (o `origin/develop` da cópia nova; o brief citava 62d6f42f). Fixtures copiadas de
`git diff origin/develop...origin/melhoria/<branch> -- tests/hooks` (só as `*-libera.json`) para
`tests/hooks_velhas/<branch>/conformidade/`, rodadas pela máquina de `tests/test_hooks.py` pelo módulo
`tests/test_fixtures_libera_velhas.py` (a develop não mudou). Esperado de cada uma: código 0 e stderr vazio.

## melhoria/trava-modelo (5 fixtures libera): 0 liberam, 5 barram

| Fixture | Hoje | Saída do hook |
|---|---|---|
| trava-modelo-config-write-libera | barra | `R-CONFORMIDADE: arquivo em vigor (.forge/config.json)` |
| trava-modelo-githooks-edit-libera | barra | `R-CONFORMIDADE: arquivo em vigor (.githooks/)` |
| trava-modelo-githooks-novo-libera | barra | `R-CONFORMIDADE: arquivo em vigor (.githooks/)` |
| trava-modelo-githooks-write-libera | barra | `R-CONFORMIDADE: arquivo em vigor (.githooks/)` |
| trava-modelo-pelo-link-do-home-libera | barra | `R-CONFORMIDADE: arquivo em vigor (.githooks/)` |

Recomendação: **cartão** (as 5: edição da cópia do modelo em `templates/projeto/` e escrita de `.githooks/` e
`.forge/config.json` seguem recusadas; a branch carrega a correção que a develop não tem).

## melhoria/mp1311-conformidade-destino (10 fixtures libera): 4 liberam, 6 barram

| Fixture | Hoje | Saída do hook |
|---|---|---|
| destino-aceita-commit-com-heredoc-e-push-na-mesma-chamada-libera | libera | rc 0, stderr vazio |
| destino-aceita-heredoc-com-apostrofo-no-commit-libera | libera | rc 0, stderr vazio |
| destino-aceita-laco-do-esperar-estado-com-cache-temporario-libera | libera | rc 0, stderr vazio |
| destino-aceita-mutante-com-sed-libera | libera | rc 0, stderr vazio |
| destino-cita-docs-qa-no-heredoc-gravado-no-tmpdir-libera | barra | `R-CONFORMIDADE: \`$TMPDIR\` com ação crítica: o hook não modela` |
| destino-echo-cita-forge-versao-no-tmpdir-libera | barra | `R-CONFORMIDADE: \`$TMPDIR\` com ação crítica: o hook não modela` |
| destino-gh-pr-checks-com-tmpdir-e-leitura-de-docs-qa-libera | barra | `R-CONFORMIDADE: \`$TMPDIR\` com ação crítica: o hook não modela` |
| destino-grep-le-claude-md-para-o-tmpdir-libera | barra | `R-CONFORMIDADE: \`${\` com ação crítica: o hook não modela` |
| destino-prova-laco-de-leitura-em-caminho-absoluto-libera | barra | `R-VERIFY: a prova da suíte só é gravada pelo pre-push e pela suíte` |
| destino-rverify-leitura-que-cita-a-prova-libera | barra | `R-VERIFY: a prova da suíte só é gravada pelo pre-push e pela suíte` |

Recomendação: **cartão** (6 barram: os 4 de `$TMPDIR`/`${` e os 2 de leitura que cita a prova da suíte).
Confirmação ao vivo: nesta sessão, chamadas de Bash com `$W`/`$b` e heredoc que cita `.forge/config.json` foram
recusadas pelo mesmo hook.

## Como se mantém
`tests/test_fixtures_libera_velhas.py` fixa o resultado de hoje (tabela `HOJE`: libera ou o trecho do stderr de quem
barra). Quando a develop passar a liberar uma delas, o teste cai e a tabela e este relatório se refazem; a branch cuja
tabela só tiver `None` pode ser apagada.

## Provas
- Vermelho (`bin/forge-testes --vermelho origin/develop --modulos test_fixtures_libera_velhas`): as duas provas
  falham na base sem as fixtures (`prova (asserção)=2`).
- Mutantes (`bin/forge-mutante tests/mutantes/v048-fixtures-libera-velhas.json`): M1 (não modelada), M2 (`.githooks/`),
  M3 (`.forge/config.json`), M4 (curinga na prova): todos morreram.
