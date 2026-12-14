---
tipo: qa
contrato: 1
pedido: release-0.49.8
branch: melhoria/v049-release-0498b
commit: cd68a8f9d9ff19f3a9733df8058f4947803cbd36
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: release-0.49.8 (leva origin/main..cd68a8f9, junção da marca do PR 1449)

- ci: cd68a8f9d9ff19f3a9733df8058f4947803cbd36 verde

CI de referência: sem PR aberto para a branch; o run `CI` da develop no `cd68a8f9` (`gh run list --commit cd68a8f9…`, id 49191669814, evento push) terminou `success` ("árvore do PR já provada"). O PR 1449 (a marca) tem `bateria`, `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `catraca`, `instalação (python 3.14)`, suíte 10/10 e teto de pulados todos `pass` (`gh pr checks 1449`). A suíte inteira não foi rodada aqui (R-QA, classe C): rodei só os módulos que a leva toca, abaixo.

A leva: 25 PRs mesclados na develop desde a main (24 de itens, entre eles o #1432 e a sua reversão #1444, mais a marca #1449), 177 arquivos, 56 de código e teste. Os itens já tiveram os portões no próprio PR (24 pareceres de QA novos em `docs/qa/`, todos `aprovado`); este parecer olha o conjunto.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 versão e CHANGELOG batem | CT-01: `plugin.json` e `dev/.claude-plugin/plugin.json` em 0.49.8; seção `[0.49.8]` com 23 entradas (uma por item; o #1365 aparece como "publicam o parecer com `publicar`", o #1432 e a reversão #1444 como a entrada "Catraca"); `changelog.d/` só com o `README.md`; `tests.test_conferir_release` 17 testes OK | manifesto divergente; fragmento sobrando | passou |
| CA-2 cada item com parecer aprovado e sem bug alto aberto | CT-02: os 24 pareceres de QA novos têm `parecer: aprovado`; `docs/qa/bugs/` sem arquivo novo na leva | item sem parecer; bug aberto | passou |
| CA-3 a leva não afrouxa regra por soma de PRs | CT-03: `git diff origin/main..HEAD -- tests/catraca.py` vazio (o #1432 e a reversão #1444 se anulam; o texto da entrada do CHANGELOG diz o que a reversão faz); `tests/config.json` sem mudança; o diff de `.github/` é só o `apt-get update` restrito, o `PR_NUMBER` no env da catraca e a matriz do diário | regra afrouxada sem destaque | passou |
| CA-4 hook `conformidade` com três PRs na leva (releitura das aspas #1441, autoria do clone #1417, autoria na sessão #1443) não se contradiz | CT-04: `test_hook_releitura_aspas` 14, `test_autoria_clone` 30, `test_autoria_na_sessao` 12 OK juntos na mesma árvore; `forge-mutante --cobertura --base origin/main`: toda condição Python mudada em `hooks/conformidade.py` sai `coberta` (ou `isenta` com justificativa: linhas 2198, 4681, 5324), nenhuma `sem mutante` | guarda sem mutante; interação entre registro de autoria e releitura | passou |
| CA-5 `forge-fechar --esperar-pareceres` (#1446) com o `em_fundo` mudado | CT-05: `test_fechar_esperar_pareceres` 21 OK, `test_fechar_trava_pr` 19 OK, `test_fechar` 116 OK; dois mutantes meus, aplicados à mão (o semáforo recusou a rodada, ver abaixo), morreram: o primeiro tira o `&` de `"$@" >"$saida_em_fundo" &` em `bin/forge-fechar` (cai `test_term_e_int_ao_pid_com_o_passo_1_em_curso_soltam_a_trava`, trava presa); o segundo tira a conferência do pedido exato em `so_parecer_ausente` (cai `test_violacao_que_nao_e_so_ausente_do_pedido_para_na_hora`) | espera de parecer de outro pedido; sinal ao pid com o filho em fundo | passou |
| CA-6 predicado único de parecer e consumidores (#1442, forge-changelog, forge-contador) | CT-06: `test_predicado_parecer` 12, `test_contador_gitlab` 7, `test_forge_repo_codigo` 32, `test_mutantes_id_unico` 4 OK | caminho com `..`, ligação, caixa | passou |
| CA-7 forge-check entrega e brief (#1434, #1430, #1440, #1427, #1445) | CT-07: `test_entrega_brief_nao_selado` 8, `test_entrega_declarado_selado` 14, `test_brief_sobre` 13, `test_brief_repo_fora` 5, `test_pq_sem_variavel_skills` 3 OK | brief não selado; Sobre inválido; repositório de código fora | passou |
| CA-8 medida e teste de máquina (#1436, #1435, #1438, #1423) | CT-08: `test_mutante_uso_da_cota` 25, `test_forge_tamanho` 73, `test_diario_mutantes_matriz` 4, `test_ci_workflow` 40, `test_jarvis_sem_reinicio` 4, `test_publicar_sonda_s1` 2 OK | cota sem medida; ponto no fim do item; parte do diário vazia | passou |
| CA-9 specs de mutante editadas na leva não perdem a guarda | CT-09: 6 specs com `de` ou `testes` editados (`par-p1-sonda-no-corpus-2`, `v0457-escopo-ponto`, `v0480-contador-versao-4`, `v0481-g2-1-publicar-3`, `v0481-g2-publicar-caminho`, `v049-fechar-trava-orfa`); li cada diff: só acompanham o texto novo do código (parêntese, `selos`, `JUNCAO_GITLAB`, `else … & fi`), o mesmo teste mata, nenhuma troca por mutante mais fraco | spec enfraquecida | passou |
| CA-10 autoria do próprio parecer no clone (#1417, #1443) funciona na prática | CT-10: este parecer foi gravado pelo Write no clone da área (`~/.forge-contrib/wt/v049-release-0498b-qa-engineer`), e o `forge-check parecer publicar` o aceitou (saída nas provas) | parecer sem registro de autoria | ver provas |

Casos de abuso de segurança, E2E e acessibilidade: não há tela nem API de produto na leva (fábrica de linha de comando e CI); os casos de abuso dos itens com gatilho estão nos testes dos próprios PRs e nos pareceres de segurança deles.

## Vermelho antes do verde
Os testes novos de regra da leva foram vistos falhando sem a implementação nos PRs de origem (pareceres de QA de cada item). Nesta passada não rerrodei o `forge-testes --vermelho` dos 24 itens; refiz só os dois mutantes acima (CT-05), que provam por mutação que os testes caem sem a guarda.

## Janela de carga
`cpu.max` do cgroup 400000/100000 (4 CPUs). Início 01:36:07 UTC: `usage_usec 341807703818`, `nr_throttled 622382`, `throttled_usec 31120684791`. Fim 01:48:39 UTC: `usage_usec 344788497340`, `nr_throttled 629313`, `throttled_usec 31454911936`. Houve estrangulamento na janela (6.931 períodos, cerca de 334 s), mas todos os módulos passaram, com o mais lento (`test_fechar_esperar_pareceres`, 54 s) bem dentro do prazo; o `cpu.pressure` não existe neste kernel (usei `cpu.stat`). A rodada de mutantes com `bin/forge-mutante` não rodou: o semáforo da máquina recusou (`load1/nproc 1.00` acima do teto 0.75, e a pasta da máquina não grava no sandbox); a prova de mutação saiu à mão (CT-05), e a diária cobre o resto da leva na fatia do dia.

## Achados
- A1 (recomendado) tests/apoio_carga_dirigida.py:30 · `forge-mutante --cobertura --base origin/main` lista `k != 'PYTHONPATH'` como `sem mutante`: o filtro do ambiente do carregamento dirigido (TIMEOUT-FIXO-TODO-MODULO-CARREGA) não tem mutante declarado; declarar um com o teste de `tests/test_ambiente_git.py` (ModoDirigido).
