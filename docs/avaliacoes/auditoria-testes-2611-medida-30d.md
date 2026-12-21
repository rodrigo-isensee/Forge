versao: 0.50.2

# Auditoria dos testes: a janela de 30 dias refeita, 21/11 a 21/12 (v049 E1.3171)

Autor: qa-engineer. Base `develop` `cbb543917` (21/12/2026). Só medida e texto: nenhum teste foi rodado, removido nem mudado
(`R-DECISAO`: tirar teste é do dono). Fecha a lacuna "não medido para os outros 20 dos 30 dias" de
`docs/avaliacoes/auditoria-testes-2611.md` (seção 1) com uma janela nova, em que a anotação do job já traz o nome do teste.
Marcas: `medido` (lido do `gh` ou do repositório hoje), `estimado` (derivado de medido com premissa dita), `não medido` (a fonte não deixou ler; nunca vira zero).

## 1. Método
- Janela: `created` de 2026-11-21 a 2026-12-21 (31 dias de calendário em UTC; o último run é de 21/12 10:53 UTC). Os runs foram lidos dia a dia
  (`created=<dia>`, 100 por página, até esgotar `total_count` de cada dia), porque uma consulta só corta em 1.000 resultados. Os 6.622 runs lidos batem com o `total_count` de cada um dos 31 dias.
- Fonte: workflow `ci.yml`, pela API do `gh` (runs, jobs e anotações de check-run). Nenhum log de job foi baixado: o host de armazenamento dos logs
  (`productionresultssa19.blob.core.windows.net`) segue fora da rede do sandbox, e uma amostra tentada foi recusada pelo sandbox. Os números de nome de teste vêm só das anotações.
- Nome de teste: a anotação do job de teste que falhou, com caminho em `tests/` e texto `modulo.Classe.metodo: <erro>`. Um teste conta uma vez por run, qualquer que seja o número de jobs (3.12 e 3.14) em que caiu.
- Duração do run verde: `updated_at` menos `run_started_at` do run (relógio, do início à última atualização, como na auditoria de 27/11; run re-executado conta só a última tentativa). Mediana e p90 por posto (nearest-rank), sobre os 4.034 runs verdes.
- Universo de hoje: AST dos `tests/test_*.py` da `develop` (`cbb543917`): métodos `test*` em qualquer classe e funções `test*` de módulo.

## 2. Tabela
| Número | Valor | Marca | Comando |
|---|---|---|---|
| Runs do `ci.yml` na janela | 6.622 | medido | `gh api -X GET repos/rodrigo-isensee/Forge/actions/workflows/ci.yml/runs -f created=<dia> -f per_page=100 -f page=<n>`, um dia por vez de 2026-11-21 a 2026-12-21; soma de `workflow_runs` = soma de `total_count` |
| Runs verdes (`success`) | 4.034 (60,9%) | medido | o mesmo, `conclusion` |
| Runs vermelhos (`failure`) | 1.499 (22,6%) | medido | o mesmo |
| Runs cancelados (`cancelled`) | 1.089 (16,4%) | medido | o mesmo |
| Runs sem conclusão (em andamento) | 0 | medido | o mesmo, `status` (todos `completed`) |
| Runs de PR, de push, de disparo manual | 5.787, 834, 1 | medido | o mesmo, `event` |
| Run verde: mediana | 7,6 min | medido | `updated_at - run_started_at` dos 4.034 verdes |
| Run verde: p90 | 14,7 min | medido | o mesmo (nearest-rank: o 3.631º de 4.034 ordenados) |
| Run verde: máximo | 76,7 min | medido | o mesmo |
| Runs re-executados (tentativa 2 ou 3) | 190 (179 com 2, 11 com 3) | medido | o mesmo, `run_attempt` |
| Vermelhos lidos por job e anotação | 1.499 de 1.499 | medido | `gh api repos/rodrigo-isensee/Forge/actions/runs/<id>/jobs` e `.../check-runs/<job>/annotations`, para cada run vermelho |
| Vermelhos com o nome do teste na anotação | 568 (37,9% dos vermelhos) | medido | o mesmo, anotação `modulo.Classe.metodo: <erro>` com caminho em `tests/` |
| Vermelhos sem nome de teste | 931 (62,1%) | **não medido** (o nome) | os 904 deles só têm o job `bateria` com "Process completed with exit code 1" (sem causa, sem nome); o log do job traria o nome e o host dele está barrado. Não se sabe quantos são teste e quantos são outro passo (cadastro, changelog, segredo, shellcheck) |
| Testes distintos que falharam (por nome, na janela) | 246 (237 existem hoje com esse nome; 9 não: removidos ou renomeados, 3 deles com o nome cortado na anotação) | medido, **piso**: só dos 568 runs com nome | as anotações acima, nomes distintos |
| Soma de falhas por nome (teste × run) | 1.035 | medido, piso | o mesmo |
| Universo de testes hoje | 10.939 | medido | AST de `tests/test_*.py` em `cbb543917`: métodos `test*` de qualquer classe mais funções `test*` de módulo. (A auditoria-conferência de 16/12 contou 10.641 só com classes de teste; a diferença é a regra de contagem, não crescimento) |
| Testes existentes que não falharam em nenhum run **com nome** | 10.702 (97,8%) | estimado | 10.939 menos os 237. Premissa: o universo de hoje vale para toda a janela (ele cresceu e testes saíram); e o piso de falhas vem dos 568 runs com nome |
| Testes que falharam e já não existem pelo nome | 9 | medido | os 246 nomes contra o universo de hoje |
| Falhas que se repetem: em 1 run só, em 5 ou mais, em 10 ou mais | 125, 35, 16 | medido (piso) | contagem de runs por nome |
| Módulos distintos com ao menos uma falha | 95 de 427 arquivos `tests/test_*.py` | medido (piso) | o nome do módulo antes do 1º ponto |
| Testes que falharam por causa do CI e não do código | não separado | **não medido** | a anotação traz o erro, não a causa; precisa de leitura dos 1.035 casos |

Comparação com a auditoria de 27/11 (janela de 10 dias): 125 testes distintos falharam de 7.139 (1,75%); agora 237 de 10.939 (2,17%) na janela de 31 dias, **ainda piso**. A conta
dos "outros 20 dias" não se completa pelo piso: 62,1% dos runs vermelhos seguem sem nome, então "97,8% não falharam" é teto do que não falhou, nunca número fechado.

## 3. Os que mais falharam (só os 16 com 10 ou mais runs)
| Runs | Teste |
|---|---|
| 181 | `test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` |
| 85 | `test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks` |
| 48 | `test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico` |
| 41 | `test_testes_tocados.MapaDoForgeCheck.test_mapa_lista_todo_modulo_que_usa_o_forge_check` |
| 33 | `test_forge.NeutralidadeDoNucleo.test_nucleo_sem_termos_de_stack` |
| 32 | `test_reval_delta.Guarda.test_caminho_de_texto_so_e_citado_como_a_lista_conhece` |
| 27 | `test_testes_tocados.MapaCobreOQueOsTestesLeem.test_todo_arquivo_lido_por_um_modulo_roda_esse_modulo` |
| 21 | `test_metricas_texto.MetricasDoTexto.test_nenhuma_metrica_passa_do_teto` |
| 18 | `test_semaforo_rodada.SemaforoDaRodada.test_rodada_sob_a_vez_da_sessao_que_a_lancou_nao_espera` |
| 16 | `test_indice_forge.IndiceDoForge.test_indice_esta_em_dia` e `...test_conferir_da_rc_0_em_dia` (16 cada) |
| 14 | `test_orcamento_instrucao.Orcamento.test_nenhum_agente_passa_do_teto` |
| 13 | `test_indice_forge.IndiceDoForge.test_toda_entrada_versionada_tem_linha` |
| 12 | `test_ambiente_git.LeituraEstatica.test_todo_repositorio_bare_recebe_a_configuracao_no_remoto` |
| 11 | `test_forge.SaidaSanitizada.test_todo_valor_de_caminho_numa_fstring_passa_pelo_sanitizador` |
| 10 | `test_fechar.Fechar.test_fechar_sem_a_e_b_ou_c_solto` |

Os 246 nomes e as contagens de runs saem do mesmo comando; a lista completa não vai neste arquivo (cabe 1.035 linhas de ocorrência). "Falhar" não diz "pegar defeito": vários
desses testes falham por esquecimento do autor (índice, mapa, lista a regenerar), o que é o pegar que se quer, mas também por ambiente. Isso não foi separado (ver a tabela).

## 4. O que a medida diz dos itens de remoção (`auditoria-testes-2611-remocoes.md`)
| Item | Falhas com nome na janela | Leitura |
|---|---|---|
| T-1, T-2, T-3, T-4, T-5, T-6, T-7, T-8 (módulo `test_pre_push_patch`), T-10 (módulo `test_pre_push_ja_no_remoto`) | 0 nos 568 runs com nome | **só piso**: 931 runs vermelhos sem nome não dizem se algum deles falhou aí. Não prova que o teste nunca pegou defeito |
| T-9 (3 módulos) | 2 de 3 módulos com 1 teste cada, 2 runs cada (`test_hooks_parecer_pasta...test_corpus_texto_passa_e_barra`, `test_hooks_parecer_repo...test_gh_pr_fora_do_repositorio_confere_no_clone_da_sessao`); `test_hook_destino_opaco` 0 | os dois que falharam são os mais perto de ter guarda de família |
| F-1 (`ConferirTodas`) | 181 runs (o teste), mais 1 de outro teste da mesma classe | confirma o maior causador de vermelho; passou de 67 de 222 runs para 181 de 1.499 vermelhos (12,1% deles) |
| F-2 (índices e mapas) | `test_indice_forge` 4 testes (16, 16, 13, 1 runs), `test_indice_fixtures` 4 testes (6, 6, 4, 2), `test_testes_tocados.Mapa*` 4 testes (41, 27, 2, 2), `PesosDaSuite` 6, `test_reval_delta.Guarda` 32 | falha por "esqueci de regenerar": é o que a regeneração no envio evitaria |

## 5. O que fica `não medido` e por quê
- O nome do teste nos 931 vermelhos sem anotação de nome: precisa do log do job (host de armazenamento barrado na rede do sandbox, `R-DECISAO`: o dono pode liberar o host ou pedir que o CI publique o resumo de falhas como anotação ou artefato).
- A causa (teste ou ambiente) de cada falha com nome.
- Cobertura por teste e a sobreposição entre grupos: nenhuma bateria rodou (ordem do dono).
- A cota de requisições da API (5.000 por hora, compartilhada) estourou uma vez durante a leitura e a leitura foi retomada depois do reset; nenhum run ficou sem leitura (1.499 de 1.499).
