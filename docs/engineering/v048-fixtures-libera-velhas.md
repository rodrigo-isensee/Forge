# Fixtures libera das branches velhas: decisão por fixture (v048 E14.800)

O levantamento do QA (E14.313) está no fim deste documento, com as tabelas e as saídas do hook. Ele mora aqui, e não em
`docs/qa/`, porque aquela pasta é de parecer do QA (o portão lê ali um arquivo com `tipo: qa` como segundo parecer).

## Decisão técnica

| Fixtures | Decisão | Por quê |
|---|---|---|
| trava-modelo, as 5 | obsoletas: apagadas | modelam a escrita no modelo (`templates/projeto/.githooks/`, `.forge/config.json`) com o alvo na raiz da sessão, que HOOK-NAO-PROTEGE-RAIZ-DO-FORGE recusa de propósito. O caso legítimo, mudar o modelo numa cópia de `wt/`, já libera na develop (sonda S1) |
| mp1311, as 4 que liberam | caso legítimo: ficam | o laço da skill esperar-estado com `XDG_CACHE_HOME` no `$TMPDIR` e o mutante com `sed -i` no código não têm fixture equivalente em `tests/hooks/`; as outras duas (heredoc com apóstrofo, commit e push na mesma chamada) ficam com elas para que a branch antiga possa ser apagada |
| mp1311, as 6 que barram | obsoletas: apagadas | `$TMPDIR`/`${` com ação crítica (4) e leitura que cita a prova da suíte (2) são travas que leem a grafia do comando; pela ordem do dono, não ganham volta (a proteção real fica no ambiente). Viram uma linha em `docs/kanban/ideias.md` da pasta de controle |

Com este PR na develop, as branches `melhoria/trava-modelo` e `melhoria/mp1311-conformidade-destino` podem ser apagadas.

- S1 · as 5 fixtures da trava-modelo com `CLAUDE_PROJECT_DIR` fora do clone (a sessão numa cópia de `wt/`) · espera:
  libera · obtido: as 5 liberam (rc 0, stderr vazio) no hook da develop `9d1f3bdd37c5`

## Como se mantém
`tests/test_fixtures_libera_velhas.py` roda as 4 legítimas e exige que liberem e que só elas fiquem na pasta. Se uma
voltar a barrar, o teste cai: o defeito é do hook, não da fixture. O mutante declarado no E14.313 saiu com as fixtures
que barram: este PR não muda guarda.

## Levantamento do QA (E14.313)

Base: develop `9d1f3bdd37c5` (o `origin/develop` da cópia nova; o brief citava 62d6f42f). Fixtures copiadas de
`git diff origin/develop...origin/melhoria/<branch> -- tests/hooks` (só as `*-libera.json`) para
`tests/hooks_velhas/<branch>/conformidade/`, rodadas pela máquina de `tests/test_hooks.py` pelo módulo
`tests/test_fixtures_libera_velhas.py` (a develop não mudou). Esperado de cada uma: código 0 e stderr vazio.

### melhoria/trava-modelo (5 fixtures libera): 0 liberam, 5 barram

| Fixture | Hoje | Saída do hook |
|---|---|---|
| trava-modelo-config-write-libera | barra | `R-CONFORMIDADE: arquivo em vigor (.forge/config.json)` |
| trava-modelo-githooks-edit-libera | barra | `R-CONFORMIDADE: arquivo em vigor (.githooks/)` |
| trava-modelo-githooks-novo-libera | barra | `R-CONFORMIDADE: arquivo em vigor (.githooks/)` |
| trava-modelo-githooks-write-libera | barra | `R-CONFORMIDADE: arquivo em vigor (.githooks/)` |
| trava-modelo-pelo-link-do-home-libera | barra | `R-CONFORMIDADE: arquivo em vigor (.githooks/)` |

Recomendação: **cartão** (as 5: edição da cópia do modelo em `templates/projeto/` e escrita de `.githooks/` e
`.forge/config.json` seguem recusadas; a branch carrega a correção que a develop não tem).

### melhoria/mp1311-conformidade-destino (10 fixtures libera): 4 liberam, 6 barram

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

Recomendação do levantamento, substituída pela decisão em `docs/engineering/v048-fixtures-libera-velhas.md`: **cartão** (6 barram: os 4 de `$TMPDIR`/`${` e os 2 de leitura que cita a prova da suíte).
Confirmação ao vivo: nesta sessão, chamadas de Bash com `$W`/`$b` e heredoc que cita `.forge/config.json` foram
recusadas pelo mesmo hook.
