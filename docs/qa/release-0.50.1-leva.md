---
tipo: qa
contrato: 1
pedido: release-0.50.1
branch: melhoria/v049-release-0.50.1b
commit: f87345ca8ecd9fedd55f269195fbb53aabf95e80
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: release-0.50.1, leva origin/main..bf60c81c (E2.2)

- ci: bf60c81c902c694ce732865b1177c99c3a973f0c verde

Comentário: a branch `melhoria/v049-release-0.50.1b` não tem PR aberto (o PR 1565 da marca já está mesclado). O sha é a junção da marca na `develop`: `gh run list --commit bf60c81c...` mostra o run `CI` (evento push, `develop`) `completed`/`success`; nele "checagem rápida (push na develop)" e "árvore do PR já provada (push na develop)" passam e o resto fica `skipped` por a árvore já ter sido provada no PR 1565. Sem rerrodada da suíte inteira (PARECER-LE-O-CI).

## Escopo testado
`origin/main` (9efc09eb, base de mesclagem e20d66f6) até `bf60c81c`: 187 commits, 114 arquivos (+4971/-218). Código tocado: `bin/forge-atualizar`, `bin/forge-check`, `bin/forge-copia`, `bin/forge-testes`, `hooks/segundo_plano.py`, `scripts/jarvis`, `scripts/promover-homolog.py`, `scripts/varredura-divida.py`; 20 specs de `tests/mutantes/`; 15 PRs da marca (#1540 a #1562) e a marca em si (15 fragmentos juntados, `0.50.1` nos dois manifestos). Pedido de controle: sim (`bin/forge-check`, `bin/forge-testes`, hook).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Os 15 PRs da leva têm QA aprovado | `docs/qa/`: cada PR da tabela do #1565 tem parecer `aprovado`, 0 bugs, linha `- ci:` (#1547 e #1552 no `v049.md`, o resto em `v049-*.md`) | 16 pareceres, nenhum com achado bloqueante | passou |
| Código da leva sem regressão | 477 testes dos 14 módulos que o diff toca, à mão (comando abaixo) | `n/a` | passou: Ran 477 tests in 372.741s, OK (skipped=3) |
| Teste novo de regra prova algo | `bin/forge-testes --vermelho origin/main` sobre 7 módulos novos ou mudados | testes que passam na base não contam | 19 provam (asserção ou API ausente), 0 caem no HEAD |
| Guardas mudadas têm mutante que morre | `bin/forge-mutante --processos 3` sobre 5 specs do diff | uma troca por guarda | passou: todos `morreu` (saída abaixo) |
| Versão e CHANGELOG da marca | `release-0.50.1.md` (E1.3) revalidado: `0.50.1` nos dois manifestos, `changelog.d/` só com o README | contagem de 15 entradas | passou |
| Leva inteira no CI | run `CI` do push da develop em `bf60c81c` | partes da suíte, mutação, instalação provadas no PR 1565 | passou (success) |
| `python3 -m unittest tests.test_forge.AntiDuplicacao` | rodado à mão antes do envio (incluído nos 477) | n/a | passou |

## Cenários e resultado real
- Comando dos testes à mão, na cópia `/root/.forge-contrib/wt/v049-release-0.50.1b-qa-engineer`: `python3 -m unittest tests.test_forge.AntiDuplicacao tests.test_brief_scratchpad_proprio tests.test_repo_codigo_brief tests.test_forge_atualizar_extra_marketplaces tests.test_hook_segundo_plano tests.test_promover_homolog tests.test_teste_de_negocio tests.test_varredura_divida tests.test_forge_check_pr tests.test_suite_partes tests.test_atualizar tests.test_jarvis_limpa_wt tests.test_cobertura_por_operando tests.test_aq5_parecer_novo` -> `Ran 477 tests in 372.741s`, `OK (skipped=3)`. Os 3 pulados não rodaram e não valem como aprovados; não identifiquei quais (a saída sem `-v` não os nomeia) e o grep de `skip` nos módulos novos da leva só acha `skipping`/`skipped` como dado de check do GitHub; o CI do head cobre o teto de pulados.
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/main --modulos test_brief_scratchpad_proprio,test_repo_codigo_brief,test_forge_atualizar_extra_marketplaces,test_hook_segundo_plano,test_promover_homolog,test_teste_de_negocio,test_forge_check_pr` -> `vermelho: base=e20d66f61476 head=bf60c81c902c`, rc=0; exemplos: `ScratchpadProprio.test_brief_de_codigo_traz_a_pasta_propria · H=ok · B=falha · prova (asserção)`; `DeclaradaNoUsuario.test_fixada_em_outra_tag_do_mesmo_endereco_para · H=ok · B=falha · prova (asserção)`; `DeclaradaNaConfiguracaoGerenciada.test_fonte_que_nao_e_objeto_e_achada · H=ok · B=erro · prova (API ausente)`. Os que "passam na base" são regressão de comportamento que já valia (guarda do contrário), não teste de correção novo.
- Mutantes (`bin/forge-mutante --processos 3` sobre `v049-scratchpad-proprio`, `v049-ci-reaproveita-entrada-invalida`, `v049-varredura-teste-declarado`, `v049-promover-frontmatter-leitor` e `-2`): `M1 a M4 morreu · bin/forge-check:11979`; `CRE1 a CRE3 morreu · scripts/ci-reaproveita.py:33-35`; `M1 morreu · scripts/varredura-divida.py:80`; `F1 a F13 morreu · scripts/promover-homolog.py`. Nenhum sobrevivente, nenhum sem veredito. As specs de `selar-repositorio` (6), `segundo-plano-p1b`, `repo-codigo-brief-2`, `atualizar-extra-marketplaces` e `copia-leve-c4` valem pelos pareceres do PR de cada uma (mutantes rodados na época) e pelo job de mutação do CI do PR 1565; esta passada não os rerrodou.
- Conferência da tabela das regras afrouxadas do corpo do PR 1565 (#1547, #1550, #1552, #1558, #1561) contra a leva: os cinco têm parecer de QA, de review e de segurança no diff; nenhum teste removido (A1 abaixo).
- Janela de carga: `/sys/fs/cgroup/cpu.pressure` não existe (PSI desligado); `cpu.stat` ao fim da rodada: `usage_usec 223879407767`, `nr_periods 746043` (contadores acumulados do cgroup, sem leitura do início para o delta): limite desta passada. A suíte e o vermelho passaram sem teste instável visto.
- Bugs abertos: nenhum.

## Achados
- A1 (recomendado) CHANGELOG.md:13 · ao copiar a tabela das regras afrouxadas para o PR da `main`, a linha do #1561 deve citar também `docs/avaliacoes/auditoria-testes-2611-remocoes.md`, além de `docs/qa/` (mesmo ponto do A1 de `docs/qa/release-0.50.1.md`).
- A2 (recomendado) docs/qa/release-0.50.1-leva.md:20 · a branch `melhoria/v049-release-0.50.1b` não tem PR: o `- ci:` vale pelo run do push da develop em `bf60c81c` (árvore já provada no PR 1565); abrir o PR dos pareceres antes do merge para os checks `bateria` e `catraca` do head existirem.
