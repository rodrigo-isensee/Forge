---
tipo: qa
contrato: 1
pedido: release-0.49.9
branch: melhoria/v049-release-0499b
commit: 80ee33d49eb441bb681aad2eea2014928dc09a3c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: release-0.49.9 (a leva inteira, origin/main..80ee33d4, E2.2)

Leva testada: `origin/main` (7e7a8a62, 0.49.8) até `80ee33d4`, a junção da marca do PR 1503: 21 PRs da develop (`git log --first-parent`), 242 commits, 165 arquivos. Um parecer só, sem revalidação anterior (escopo completo). A fábrica é de linha de comando e CI: não há tela nem API de produto, então E2E e acessibilidade não se aplicam; os itens com gatilho de segurança têm os casos de abuso nos PRs de origem e o parecer de segurança da própria leva (E2.4).

- suíte: 80ee33d49eb441bb681aad2eea2014928dc09a3c rc=0 módulos=test_catraca,test_ci_local,test_ci_mutacao_job,test_conferida_por_branch,test_diario_mutantes_prazo,test_fechar_p3_sem_execucao,test_forge_abrir_pr,test_forge_check_entrega,test_forge_copia_base,test_forge_erros,test_fechar,test_forge,test_forge_pronto,test_governanca,test_hooks_agentes_autor,test_jarvis_aviso_main_verde,test_jarvis_limpa_wt,test_meta85_revalida,test_pq_sem_variavel_skills,test_promover_homolog,test_ritmo,test_selo_e_entrega,test_suite_partes,test_trilha_forge_check,test_vigiar_ci,test_volta_por_delta,test_voltas_entrega
- ci: 1a344907f16675d9ad5ec6cd0b795ac1fc451938 verde

CI: a branch ainda não tem PR (o dos pareceres sai na E3.1), então não há `gh pr checks` do `Revisar-sha` para citar e a linha `- ci:` fica para o parecer revalidado depois do PR. O que existe no mesmo sha: o run `CI` de push na develop do `80ee33d4` (id 49458892299) concluído `success` (`checagem rápida (push na develop)` success, as suítes do push `skipped` por a árvore já ter sido provada no PR), e no PR 1503 (head 1a81eea0, junção `80ee33d4`) todos os checks `pass` (suíte partes 1 a 10, `bateria`, `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `catraca`, `catraca (conferência)`, `instalação (python 3.14)`, `mutação (lista das specs)`, `mutação (specs do diff)`, `teto de pulados`, `árvore já provada na develop`). A árvore de `80ee33d4` é a do 1503; a branch desta revisão só soma `docs/devops/` e `docs/security/`.

## Critério → teste → resultado
Critérios da leva (o pedido não traz `CA-n`; os da linha da release, como nas versões anteriores).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 versão e CHANGELOG batem | CT-1: `plugin.json` e `dev/.claude-plugin/plugin.json` em 0.49.9 (main: 0.49.8); `CHANGELOG.md` com `## [0.49.9] - 2026-12-15` (7 Adicionado, 4 Alterado, 10 Corrigido) e `[Não publicado]` vazio; `changelog.d/` só com `README.md`; `python3 scripts/conferir-release.py --base origin/main` → `ok: changelog.d/ sem fragmentos pendentes`, `versão base: 0.49.8 \| versão da release: 0.49.9` | fragmento sobrando; versão divergente entre os dois manifestos | passou |
| CA-2 cada PR da leva tem parecer de QA aprovado e nenhum bug alto aberto | CT-2: nos 21 merges (`git log --first-parent`) o diff de cada um traz o parecer `docs/qa/v049-<item>.md` (ou `v049.md` no 1495) com `parecer: aprovado` (21 de 21); `git diff origin/main..HEAD -- docs/qa/bugs` vazio; nenhum bug aberto em `docs/qa/bugs/` | PR sem parecer; parecer não aprovado; bug aberto | passou |
| CA-3 a leva não afrouxa regra de código por soma de PRs | CT-3: o diff de código da leva em `tests/catraca.py` é 1 linha, e só ACRESCENTA `bin/forge_check_` a `PROTEGIDOS` (aperta); `hooks/agentes.py` ganha `registrar_recusa(hook, "branch", …)` e `"branch"` em `MOTIVOS_DA_RECUSA` (só registro, a recusa de R-TETO é a mesma); `tests/config.json` e `.githooks/` sem diff; `ci.yml` (+72 linhas) e `diario.yml` ficam com o parecer de devops; a tabela das regras afrouxadas do corpo do 1503 é do review (E2.1) | regra afrouxada sem destaque | passou |
| CA-4 os testes que o diff toca passam | CT-4: 29 módulos de teste novos ou mudados na leva, 27 rodados na cópia limpa do head (abaixo; `test_testes_tocados` e `test_placar` ficam para o CI): 2 418 testes, `OK` nas duas levas | regressão em guarda, ritmo, copia, voltas, promover | passou |
| CA-5 specs de mutante editadas ou novas não perdem a guarda | CT-5: `forge-mutante --cobertura --base origin/main`: 129 linhas de guarda `coberta`, nenhuma condição Python `sem mutante`; as `texto sem mutante` são só manifesto de versão, `ci.yml` (devops), `scripts/jarvis:19` (ajuda) e duas mensagens de `bin/forge-fechar` (1629, 1661); `--conferir` rodado por PR (um por merge, base = 1.º pai): 18 de 21 `conferidas: o trecho de cada spec do diff está no lugar`, 3 com `id de mutante repetido` (A1) | spec enfraquecida; guarda sem mutante | passou, com A1 |
| CA-6 guardas novas da leva têm teste que cai sem elas (mutação no diff) | CT-6: 7 mutantes à mão, abaixo; todos morreram com o controle verde | guarda sem teste que a prove | passou |
| CA-7 CI do head verde | CT-7: sem PR da branch; o CI do mesmo conteúdo (push na develop e PR 1503) está verde, acima; a linha `- ci:` do head fica para a revalidação com o PR da E3.1 | n/a | pendente do PR (não bloqueia, ver Achados) |

## Vermelho antes do verde
Os testes novos de regra da leva foram vistos falhando sem a implementação nos pareceres dos 21 PRs de origem. Nesta passada não rerrodei `forge-testes --vermelho` (a leva já está na develop e a base é a main de 242 commits atrás, o que apagaria tudo); a prova por mutação abaixo mostra que os testes caem sem cada guarda sorteada.

## Testes afetados (na cópia limpa do `80ee33d4`)
Cópia feita com `forge-copia clone --revisao`. Módulos de teste que o diff da leva cria ou muda (`git diff --name-only origin/main..HEAD -- tests/test_*.py`):
- `python3 -m unittest tests.test_catraca tests.test_ci_local tests.test_ci_mutacao_job tests.test_conferida_por_branch tests.test_diario_mutantes_prazo tests.test_fechar_p3_sem_execucao tests.test_forge_abrir_pr tests.test_forge_check_entrega tests.test_forge_copia_base tests.test_forge_erros` → `Ran 861 tests in 495.622s` · `OK`.
- `python3 -m unittest tests.test_fechar tests.test_forge tests.test_forge_pronto tests.test_governanca tests.test_hooks_agentes_autor tests.test_jarvis_aviso_main_verde tests.test_jarvis_limpa_wt tests.test_meta85_revalida tests.test_pq_sem_variavel_skills tests.test_promover_homolog tests.test_ritmo tests.test_selo_e_entrega tests.test_suite_partes tests.test_trilha_forge_check tests.test_vigiar_ci tests.test_volta_por_delta tests.test_voltas_entrega` → `Ran 1557 tests in 1964.173s` · `OK`.
- `tests.test_testes_tocados` e `tests.evals.test_placar` não rodaram inteiros aqui (módulo longo, a carga alta): o primeiro entrou só como o controle verde do mutante 7; ambos rodam no CI do PR.
A suíte completa roda no CI do PR da E3.1, não aqui.

## Mutação no diff
`bin/forge-mutante tests/mutantes/v049-testes-sem-mapa-2.json` recusou antes de rodar: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado` (rc 2). Não contornei: apliquei à mão, numa cópia limpa (`git clone --no-hardlinks`, mutante aplicado e desfeito no arquivo da cópia, nunca na árvore do autor), um mutante por classe de guarda das últimas levas, com o controle do módulo verde antes. Todos morreram (`FAILED`, rc 1):
- mutante 1 `hooks/agentes.py`: retirada a linha `registrar_recusa(hook, "branch", …)`; `tests.test_hooks_agentes_autor` · `FAILED (errors=1)`.
- mutante 2 `bin/forge_voltas.py`: `if fora is not None:` → `if False:`; `tests.test_voltas_entrega` · `FAILED (failures=3)`.
- mutante 3 `bin/forge_voltas.py`: `if not partes or falta:` → `if not partes:`; `tests.test_voltas_entrega` · `FAILED (failures=1)`.
- mutante 4 `bin/forge_voltas.py`: `fins[ultima] > inicio` → `>=`; `tests.test_voltas_entrega` · `FAILED (failures=1)`.
- mutante 5 `tests/catraca.py`: retirado `"bin/forge_check_"` de `PROTEGIDOS`; `tests.test_catraca` · `FAILED (failures=1)`.
- mutante 6 `scripts/promover-homolog.py`: `and "parecer" not in campos` retirado (contrato 0 com parecer não aprovado passaria); `tests.test_promover_homolog` · `FAILED (failures=2)`.
- mutante 7 `bin/forge-testes`: o ramo `elif pedidos and (so_modulos := modulos_sem_mapa(pedidos))` → `elif False`; `tests.test_testes_tocados` · `FAILED (failures=1, skipped=1)`.
As cerca de 130 mutantes declarados nas specs da leva (129 linhas `coberta` no `--cobertura`) já rodaram nos PRs de origem e na diária; não os rerrodei por inteiro (semáforo recusou).

## Janela de carga
`cpu.max` do cgroup 400000/100000 (4 CPUs); `cpu.pressure` não existe neste kernel (usei `cpu.stat`). Início 04:00:20 UTC: `usage_usec 170744117334`, `nr_throttled 253275`, `throttled_usec 25408251830`. Fim 04:46:05 UTC: `usage_usec 181278148267`, `nr_throttled 276515` (23 240 períodos estrangulados na janela, `load1` entre 4,7 e 8,7). Todos os módulos rodados passaram apesar do estrangulamento; o semáforo do `forge-mutante` recusou por carga e por isso a mutação foi à mão.

## Achados
- A1 (recomendado) tests/mutantes/v049-brief-gerar-cache.json:78 · ids de mutante repetidos entre specs do mesmo pedido: os oito ids da spec colidem com v049-brief-cache-modulo, v049-apoio-cpu-periodo-zero e v049-ci-validate-pino; `--conferir` sai 1 no 1491 (também no 1492 e no 1447, pares antigos); renumere ou divida por pedido.
