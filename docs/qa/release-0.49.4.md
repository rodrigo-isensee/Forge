---
tipo: qa
contrato: 1
pedido: release-0.49.4
branch: melhoria/release-0.49.4
commit: 495f6eff38469c1c8219de6c93038a8018800c44
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: release-0.49.4, a leva inteira contra a main (E2.2, PR 1342)

Escopo: `origin/main..495f6eff` (topo da develop com a marca, 151 commits): 15 itens do CHANGELOG `[0.49.4]` mais a marca (versão 0.49.4 nos dois `plugin.json`, fragmentos apagados). Sem UX nem API; as obrigações são as de cada item e as regras que tocam. `origin/main` é ancestral do head.

## CI
- ci: 495f6eff38469c1c8219de6c93038a8018800c44 verde
- leitura: `gh run list --branch develop --commit 495f6eff38469c1c8219de6c93038a8018800c44`: `completed success` (CI, push na develop, #1342). Não rerrodei a suíte inteira.

## Critério → teste → resultado (os 15 itens do CHANGELOG)
Os 15 bullets do `[0.49.4]` (5 Adicionado, 2 Alterado, 8 Corrigido) batem um a um com os 15 PRs da tabela do PR 1342. Cada item tem parecer de QA `aprovado` no head do próprio PR em `docs/qa/` (0 bugs críticos e altos; frontmatter lido).

| Item (PR) | Parecer de QA do item | Teste que cai sem ele | Fronteira protegida | Resultado |
|---|---|---|---|---|
| testes-afetados leva test_ambiente_git (1325) | v049-testes-corte-barato | `test_forge_testes_corte_barato` | plano reduzido acima de 1.000 testes | ok |
| copia worktree recusada (1327) | v049-copia-worktree-msg | `test_forge_copia_worktree_msg` (2, OK aqui) | recusa do git não diz "já existe" | ok |
| cobertura de `if:`/`run:` no YAML (1319) | v049-mutante-cobertura-yaml | `test_forge_mutante` | chave com aspas, tag, mapa em fluxo, tabulação na coluna 0 | ok |
| janela de carga no parecer (1324) | v049-qa-janela-carga | `test_qa_janela_carga` (13, OK aqui) | sem janela sai inconclusivo | ok |
| movimento `--topo` (1320) | v049-movimento-topo | `test_sobreposicao_quadro` (98, OK aqui) | sem a opção nada muda | ok |
| limpeza ao fechar e `--limpar` (1329) | v049-limpeza-jarvis-forge | `test_jarvis_forge_limpeza` | `FORGE_LIMPEZA=0`, teto de 300 s, rc do claude | ok |
| modelo do PR, seções opcionais (1331) | v049-pr-reversao-modelo | `test_pull_request_modelo`, `test_forge_abrir_pr` | catraca não exige as seções | ok |
| proximo: origem da marca (1332) | v049-proximo-depende-release | `test_proximo` (44, OK aqui) | outras dependências seguem exigindo Pronto | ok |
| mutantes forge_dono M12, M14, M22 (1333) | v049-pendentes-forge-dono | spec ancorada (`--cobertura` sem achado) | trecho único | ok |
| ADR 0019 emenda CA (1335) | v049-adr-0019-publicacao | texto da ADR, sem guarda de código | n/a | ok |
| mutantes M22 e M5 (1334) | v049-pendentes-catraca-suite | specs ancoradas | trecho único | ok |
| mutantes do pre-push (1337) | v049-pendentes-prepush | specs ancoradas | ocorrência única | ok |
| entrega: recusa diz o que falhou (1336) | v049-entrega-recusa-causa | `test_forge_check_entrega` (25, OK aqui) | rc e `não cumpriu` iguais | ok |
| catraca: conferência do parecer (1338) | v049-catraca-autoria-pura | `test_catraca_autoria` (25, OK aqui) | vale, falta, diverge; dormente | ok |
| recibo sem contagem (1339) | v049-recibo-sem-contagem | `test_hook_recibo` (58, OK aqui) | caso comum com N segue igual | ok |

Marca (versão e junção): `plugin.json` e `dev/.claude-plugin/plugin.json` em 0.49.4 e igual ao `## [0.49.4] - 2026-12-08`; `changelog.d/` só com o `README.md`. Sem código próprio.

## Regras afrouxadas do período (1327, 1324, 1320, 1332, 1336, 1338)
Li a tabela do PR 1342 contra o diff dos arquivos de controle (`bin/forge-check`, `bin/forge-copia`, `bin/forge-testes`, `tests/catraca.py`, `skills/qa-testing/SKILL.md`).

| PR | Arquivo de controle | O que o diff faz | Afrouxa? |
|---|---|---|---|
| 1327 | `bin/forge-copia`, `bin/forge-testes` | muda a mensagem da recusa; rc e efeito iguais | não |
| 1324 | `bin/forge-testes`, `skills/qa-testing/SKILL.md` | acrescenta condição (janela de carga) ao parecer de velocidade e E2E; aperta | não |
| 1320 | `bin/forge-check` (`movimento`) | parâmetro `topo` opcional, padrão `False`; sem a opção igual | não |
| 1332 | `bin/forge-check` (`proximo`) | só a marca `release-<n>.<n>.<n>` deixa de listar como bloqueio o pedido de origem (o 1.º do Depende de:); o resto segue exigindo Pronto, com teste | estreito, por desenho (rótulo e motivo no PR) |
| 1336 | `bin/forge-check` (`entrega`) | só o texto das recusas; rc, `resultado` e estado `erro` iguais | não |
| 1338 | `tests/catraca.py` | função nova de conferência, sem chamador (dormente); nada decide ainda | não |

O 1332 é o único com efeito real (um bloqueio a menos, num caso fechado e testado); está declarado e revisado no portão do item. Nenhuma outra regra protegida foi tocada pela marca.

## Provas desta passada
- `bin/forge-mutante --cobertura --base origin/main`: sem condição Python sem mutante; os só-texto (`plugin.json:3`, versão) não são guarda; `spec editada` nas 7 specs de ancoragem (itens 1333, 1334, 1337), sem mutante novo a cobrir. Os `declarado, não provado` de `tests/catraca.py` (specs `v049-e1819-*`) são da leva anterior e ficam como estão.
- Mutantes do 1338, uma spec reprovada por mim: `bin/forge-mutante tests/mutantes/v049-e1819-1.json`: M1 a M8 `morreu` (M4 por erro do teste declarado sob o mutante, controle verde). O semáforo da máquina falhou no sandbox e a rodada seguiu pela folga do load, como a ferramenta avisa.
- Testes afetados no head, um por vez, `FORGE_SUITE_PROCS=1`, sem `-I`: os 7 módulos marcados "OK aqui" passaram (2, 13, 98, 44, 25, 25 e 58 testes). A suíte inteira é a do CI.
- Sem teste pulado: `git diff origin/main..HEAD -- 'tests/*.py'` sem `skip` nem `expectedFailure` adicionado.
- Vermelho dos itens: não rerrodei; cada item o colou no seu parecer e a marca não traz teste.

## Veredito
Aprovado no head 495f6eff. Os 15 itens do CHANGELOG têm parecer de QA aprovado e, nos amostrados, teste que passa e mutante que morre; a tabela das afrouxadas confere com o diff e só o 1332 tem efeito, estreito e testado. CI de push da develop verde. 0 bugs críticos e altos.
