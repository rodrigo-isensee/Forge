---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-metrica-inicio-develop
commit: 4b487274ec5dda48431bddfea4d1614d65fbf2b0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049-metrica-inicio-develop (E1.2590), PR 1564

Obrigações: `docs/kanban/metrica-inicio-develop.md` (seções 1, 4.1 a 4.9 e 5). Sem UX nem API. Offline, só git local (`R-CUSTO`). Cópia própria `/root/.forge-contrib/wt/v049-metrica-inicio-develop-qa-engineer` no head `4b487274`.

- ci: 4b487274ec5dda48431bddfea4d1614d65fbf2b0 verde
`gh pr checks 1564` no head: todos os checks `pass` (suíte 1 a 10 de 10, 3.12; instalação 3.14; mutação das 4 specs do diff; teto de pulados; bateria (pareceres, passos, verificações longas)); `skipping` só os de push na develop. Sem check pendente ou vermelho.

## Achados
- A1 (recomendado) bin/forge-contador:171 · Logo depois de um release a `changelog.d/` só tem o README: `fragmentos` devolve 0 (não None) e o resumo sai "divergencia: 22 itens e 0 fragmentos" (reproduzido na 0.50.0), alarme falso. Tratar 0 fragmentos como sem fragmentos.
- A2 (recomendado) docs/kanban/metrica-inicio-develop.md:24 · A seção 3 diz que a 0.50.1 são os 14 itens da develop de `bd671ab`, mas aí a ferramenta dá 13 (falta o #1561, de 14:20); os 14 valores saem em `950a9a1a`. Corrigir o sha; 0.50.0 só reproduz com `--ref e20d66f6`, não `--ref v0.50.0` (0 itens).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 1 e 5: linha `inicio-develop:` e lista por item com a fonte do t0 | `test_dois_itens_com_o_proprio_t0_e_valores_abaixo_de_20`, `test_sem_quadro_a_fonte_e_o_commit` | menos de 20: valores | passou; os mutantes de `:293` e `:294` morrem |
| 1: P50/P85 só com 20 ou mais | `test_p50_e_p85_com_20_itens` | 20 itens (fronteira) | passou |
| 1: PR homolog, main, release-* não é item | `test_pr_de_homolog_main_e_release_nao_e_item` | nome exato do ramo | passou |
| 4.1 / 4.3 volta e reaberta não reiniciam t0 | `test_volta_e_branch_reaberta_nao_reiniciam_o_t0` | t0 = 1.º commit | passou |
| 4.2 cada PR com o seu t0 | `test_dois_itens_com_o_proprio_t0_...` | dois itens | passou |
| 4.4 squash não medido | `test_squash_nao_e_medido` | sem pais | passou |
| 4.5 mais de 50 commits / merge da homolog ou main | `test_mais_de_50_commits_nao_e_medido`, `test_50_commits_ainda_e_medido`, `test_merge_da_homolog_na_branch_nao_e_medido`, `test_merge_de_outra_branch_com_main_no_nome_ainda_mede` | 50 e 51; nome exato, não substring | passou |
| 4.6 sem quadro cai em commit | `test_sem_quadro_a_fonte_e_o_commit` | n/a | passou |
| 4.7 fora da develop não é item | `test_branch_fora_da_develop_nao_e_item` | vazio: 0 itens | passou |
| 4.8 fusos e t1 antes de t0 | `test_fusos_diferentes_e_t1_antes_de_t0` | -03:00 contra UTC; t1<t0 | passou |
| 4.9 janela pela marca fora da linha, divergência | `test_janela_pela_marca_fora_da_linha_e_divergencia_de_fragmentos`, `test_fragmentos_iguais_aos_itens_sem_divergencia` | marca na homolog | passou; o mutante de `:141` (`--merged`) morre |
| Erros: sem commit próprio, data ilegível, `--inicio` com `--por-dia` | `test_merge_sem_commit_proprio_nao_e_medido`, `test_data_ilegivel_do_merge_e_erro_com_o_sha`, `test_inicio_com_por_dia_e_recusado` | rc 2, mensagem | passou |
| 5: valores reais (0.50.1: 14; 0.50.0: P50 194, P85 597; PR 1551 não medido) | conferência manual abaixo | n/a | conferido |

## Provas
- Vermelho, `bin/forge-testes --vermelho bd671ab843c37e6c488045da56bd6206873bc16e --modulos test_forge_contador`, rc=0: `vermelho: base=bd671ab843c3 head=4b487274ec5d módulos=test_forge_contador (restrito por --modulos)`; revertidos à base `bin/forge-contador`, `changelog.d/...`, `docs/kanban/...`. Os 17 testes de `InicioDevelop` saem `H=ok · B=falha · prova (asserção)`; contagem: `não prova (passa na base)=53; prova (asserção)=17` (os 53 são os anteriores). Nenhum cai no HEAD.
- Mutação, `bin/forge-mutante` nas 4 specs (`v049-metrica-inicio-develop.json`, `-2`, `-3`, `v0480-contador-versao-4.json`), rc=0: os 19 mutantes das 3 specs novas e os 8 de `v0480-contador-versao-4.json` saem `morreu`, incluindo o realinhado (`if frag is not None:` para `if True:`, `bin/forge-contador:106`, `morreu`). Sem sobrevivente, sem "sem veredito".
- Cobertura, `bin/forge-mutante --cobertura --base bd671ab8...`: todas as condições mudadas saem `coberta` por mutante declarado.
- Valores contra a especificação (`bin/forge-contador --inicio`): `--ref 950a9a1a` dá 14 itens, valores 114 509 277 96 78 421 308 109 400 344 592 434 217 669, nao-medidos=0, iguais aos da tabela; `--ref e20d66f6` (a develop antes da promoção) dá `22 itens, P50 194 min, P85 597 min`; `--ref e6efd027` dá `inicio: #1551 não medido (207 commits, história alheia)`. Ver A2 para os refs.
- `python3 -m unittest tests.test_forge.AntiDuplicacao`: `Ran 2 tests ... OK`.
- Janela de carga (cgroup, `cpu.stat`, sem `cpu.pressure`): início usage_usec 216083669109, nr_throttled 318243, throttled_usec 52032075928; fim usage_usec 216561675926, nr_throttled 318816, throttled_usec 52095523243 (63 s de estrangulamento em toda a rodada; nenhum prazo estourado, nenhum mutante sem veredito).

## Bugs
Nenhum.

## Veredito
Aprovado em 4b487274. Os dois achados são recomendados e viram cartão depois do merge.
