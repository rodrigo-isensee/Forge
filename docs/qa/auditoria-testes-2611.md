---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-testes-doc
commit: a5e46a5cdf7ab4070fcb556e7622253474c6db49
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# Auditoria dos testes (E33.1, pedido v0481, F6 do estudo de atrito 26/11)

Autor: qa-engineer. Branch `auditoria-testes`, base `develop` (origin/develop `0ee707eee` na leitura). Só leitura e medida: nenhum teste mudou
e nada foi commitado. Tirar teste é afrouxar (R-DECISAO): toda remoção da seção 4 vai ao dono, uma por uma; nada nesta página remove.

Ordem do dono: sem bateria nem cobertura no computador. Fontes usadas: `gh` (runs, jobs e anotações dos check-runs, janela de 28/10 a 27/11),
`tests/pesos-d4.json` (peso medido de cada módulo, commitado em 26/11) e leitura do código e dos `tests/mutantes/*.json` da `develop`.

## 1. O que foi medido e o que é lacuna
| Pedido do brief | Medida | Estado |
|---|---|---|
| Testes que não falharam em 30 dias | anotações dos jobs `suíte (...)` que falharam, com o nome do teste | **só 10 dias** (17/11 a 27/11). Antes de 17/11 a anotação diz só "Process completed with exit code 1" (111 runs com a suíte vermelha, sem nome de teste). Lacuna de 20 dias, sem como recuperar sem o log do job |
| Grupos que cobrem as mesmas linhas | cobertura | **lacuna**: o job `cobertura (informativa)` publica o número no resumo do job (só no push na main), e o resumo só sai pelo log, cujo download o ambiente barrou (host de armazenamento de logs do GitHub fora da lista de rede). Sobreposição lida por substituto: mutantes declarados, `glob` de fixtures e leitura (seção 3) |
| Testes de tamanho de texto e forma de mensagem | análise do código (AST dos 258 módulos) | feita (seção 5) |
| Defeito que cada remoção deixaria de pegar, "conferido pelos mutantes" | `tests/mutantes/*.json` | feita por declaração (qual mutante cita o teste); **os mutantes não foram rodados** (rodar mutante é rodar teste no computador) |

## 2. Medidas do CI (28/10 a 27/11, `ci.yml`)
- 2.770 runs (leitura de 27/11, por consultas dia a dia; a hora do corte do último dia não foi anotada na época. Refeita em 12/12, a mesma janela `created=2026-10-28..2026-11-27` dá 2.500 runs, 1.119 verdes, 711 vermelhos e 1.130 cancelados, diferença de causa não apurada; a contagem não é reproduzível ao número, vale como ordem de grandeza): 1.070 verdes (38,6%), 628 vermelhos (22,7%), 1.066 cancelados (38,5%), 6 sem conclusão. 2.191 de PR e 578 de push.
- Run verde: mediana 10,2 min, p90 19,5 min, máximo 42,8 min (relógio, do início à última atualização).
- Dos 624 runs vermelhos lidos, 341 falharam em teste da suíte; 283 não (aguardando parecer, fragmento de changelog, segredo, shellcheck, versão). 
  A suíte inteira roda duas vezes por run (3.12 e 3.14, 5 partes cada): um run de PR de amostra (45740912274) somou cerca de 63 min de runner só nas partes.
- Peso da suíte (`tests/pesos-d4.json` em 0ee707eee, de 26/11: 309 entradas e 5.349 s; **filtro: só as 261 entradas que são módulo com arquivo `tests/test_*.py`, fora as 48 chaves de classe como `test_forge.ForgeCheck`**, que somam 1.327 s): 4.022 s de CPU somados; 25 módulos pesam 52%; **os 32 módulos de texto e tamanho somam 29 s (0,7%)**.
  Tirar teste de texto quase não muda o tempo do CI; o tempo está em hooks, catraca, forge-check, fechar e mutante.
- Nos 10 dias com nome: 222 runs com teste nomeado, **125 testes distintos falharam** (de 7.139 métodos de teste): 98,2% não falharam. 44 módulos falharam, 214 não
  (3.854 testes, cerca de 2.415 s do peso).
- **52% desses 222 runs vermelhos (116) caíram só em guardas de cadastro ou deriva** (classificação por nome do teste, abaixo): o autor esqueceu de regenerar um índice,
  um mapa, um peso, uma spec de mutante. Em 106 runs falhou ao menos um teste de comportamento.

Testes que mais falharam na janela (runs vermelhos em que apareceram):
| Runs | Teste | Natureza |
|---|---|---|
| 67 | `test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` | deriva: spec de mutante já não casa com a fonte depois do merge da base (30% de todos os runs com teste nomeado) |
| 19 | `test_hooks.Hooks.test_liberar_ou_provar_a_carga_recusa_a_sonda_s1` | comportamento do hook (carga da máquina) |
| 17 | `test_hooks_volta_corpus...test_corpus_nos_dois_hooks` | comportamento (corpus) |
| 16+6 | `test_ambiente_git.LeituraEstatica` (2 testes) | varredura estática: "nenhum módulo roda git sem o ponto único" |
| 15+6 | `test_testes_tocados.Mapa*` (2 testes) | cadastro: mapa arquivo para módulo |
| 13 | `test_forge.NeutralidadeDoNucleo...` | R-NEUTRO (varredura de texto) |
| 13+13+10 | `test_indice_forge` (3), 12+12+10+2 `test_indice_fixtures` (4) | cadastro: índice gerado em dia |
| 13 | `test_reval_delta.Guarda...` | cadastro |
| 12+12+5 | `test_metricas_texto`, `test_orcamento_instrucao`, `test_jarvis_nucleo.OrcamentoDeInstrucao` | teto de tamanho do texto de instrução |
| 7+5 | `test_forge.PesosDaSuite` (2 testes) | cadastro: peso de módulo |

## 3. Tabela por grupo
Peso em segundos de CPU (`pesos-d4.json`); "falhou" é em runs da janela de 10 dias; "mut." é quantos mutantes declarados citam o módulo como o que o mata.
Há 8.269 mutantes em 1.164 specs; 51 módulos (383 testes) não são citados por nenhum.

| Grupo | Módulos / testes / peso | Falhou (10d) | Mut. | Sobreposição e leitura | Decisão |
|---|---|---|---|---|---|
| Gigantes: `test_forge` (646 t), `test_hooks` (268 t), `test_catraca` (453 t) | 3 / 1.367 / 497 s | 38, 36, 5 | 363, 991, 227 | arquivos de 340 a 500 KB, 88 e 24 e 43 classes; cada classe é uma obrigação própria | manter; dividir por classe é de manutenção, não de auditoria |
| `test_forge_mutante` | 1 / 157 / 122 s | 67 | 315 | o `ConferirTodas` é a maior causa de vermelho; confere as 1.164 specs a cada run | manter o teste; forma vai ao dono (F-1, seção 4) |
| Guardas de cadastro: `test_indice_forge`, `test_indice_fixtures`, `test_reval_delta`, `test_testes_tocados`, `test_comando_pronto`, `test_forge.PesosDaSuite` | 6 / ~240 t / ~90 s | 13, 12, 13, 21, 6, 12 | 19, 14, 51, 129, 4, - | falham quando o autor esquece de regenerar; pegam esquecimento, não defeito de comportamento | manter; forma (regenerar na ferramenta, F-2) vai ao dono |
| Texto de instrução e tamanho: `test_metricas_texto`, `test_orcamento_instrucao`, `test_brief_tamanho`, `test_forge_tamanho`, `test_hook_ordens_teto`, `test_pesos_teto`, `test_maquina_teto`, `test_r_limites` | 8 / 108 t / 17 s | 12 (`metricas_texto`), 12 (`orcamento`), 0 nos outros 6 | 0, 0, 50, 24, 23, 0, 23, 4 | medem teto de caracteres, linhas e palavras do texto que o agente lê (R-BRIEF, orçamento de instrução); são obrigação nomeada | manter |
| Texto de frase e âncora: `test_textos_*` (4), `test_clareza`, `test_aq1_texto`, `test_achado_teto_doc`, `test_modelos_*` (3), `test_pergunta_maior_menor`, `test_permissao_agentes_md`, `test_invariante_gatilho`, `test_guia_varios_projetos`, `test_jarvis_nucleo` | 17 / ~150 t / ~3 s | 9 (só `jarvis_nucleo`) | 0 a 4 (`jarvis_nucleo` 3) | desde a 0.44.2 conferem âncora e ID, não frase; restam 29 testes de frase literal em documento sem falha e sem mutante (4.4). Duplicatas na seção 4 | juntar os módulos de 1 a 3 testes; 10 testes vão ao dono para tirar |
| Forma de mensagem de ferramenta (asserção só de texto na saída) | 558 testes em ~90 módulos | 4 testes | 177 sem mutante | são o contrato que o agente, o hook e o conferente leem; o `assertIn` de rótulo (`decisões: falta`, `aviso:`) é o parser do consumidor | manter; reduzir só se o formato sair do uso |
| Família `test_fechar*` | 34 / 515 t / 623 s | 5 (`test_fechar`) e 5 (`checks_do_head`) | 0 a 76 por módulo | cada módulo reaproveita o ambiente de `test_fechar.Fechar` (repositório, `gh` e `forge-check` falsos); 7 módulos têm de 1 a 13 testes e 0 mutante (`tmp`, `sha_arvore`, `vars_vazias`, `aviso_rotulo`, `config`, `faixas`, `pr_numero`) | manter; juntar os de 1 a 2 testes (J-1) |
| Família `test_pre_push*` e `test_prepush*` | 16 / 317 t / 239 s | 1, 1 | 0 a 48 | testam rodar suíte, afetados, fila, trava e pular a suíte no hook local; o F6 tira a bateria obrigatória da máquina | manter até o F6 (E32.1/G3) entregar; depois reavaliar (T-8, T-10) |
| Hooks: fixtures e corpus (`test_hooks` fatias, `test_hooks_parecer_pasta/_repo`, `test_hook_destino_opaco`, `test_hooks_volta_*`, `test_conformidade_*`) | ~14 módulos / ~600 t / ~600 s (estimativa por soma de pesos) | 36 (`test_hooks`), 17 (`volta_corpus`), 0 nos demais | 991 (`test_hooks`) e outros | **as quatro fatias de `test_hooks.Hooks.test_fixtures_fatia_N` já rodam `FIXTURES.glob("*/*.json")` inteiro; `pasta`, `repo` e `destino_opaco` rodam um subconjunto das mesmas fixtures de novo, "para os mutantes rodarem rápido"** (docstring deles) | juntar na suíte do CI (T-9); manter os módulos para o mutante |
| Oráculos EXT-1: `test_oraculo_sempre_atual`, `test_oraculo_v047` | 2 / 62 / 90 s | 0 | 9 | contrato de portão; o hook barra a escrita do autor; sobrepõe `test_sempre_atual` (103 t, 243 mutantes) | manter (juntar só por decisão do dono) |
| Controle de segurança com gerador e oráculo de bash: `test_conformidade_opaco`, `test_hooks_parecer_matriz`, `test_hooks_volta_lancador/propriedades/corpus` | 5 / ~80 t / ~250 s (estimativa) | 17 (`volta_corpus`), 3 (`volta_propriedades`) | 40 (`parecer_matriz`), 47 (`volta_corpus`) | geradores com oráculo independente; caros porque cruzam dimensões | manter |
| Módulos de 1 a 3 testes (arquivo por item) | 32 módulos / 69 t (22 sem mutante) | 1 | 0 | `test_permissao_agentes_md`, `test_invariante_gatilho`, `test_pergunta_maior_menor`, `test_ambiente_sem_auto_update`, `test_qa_lote_l10`, `test_jarvis_n_jar_a`, `test_textos_dono_f7`, `test_pesos_teto`, `test_metricas_texto`, `test_modelos_parecer_avisos_2`... | juntar (J-1) |
| Resto (módulos de comportamento de uma ferramenta, fora os acima) | o que sobra dos 258 módulos | 1 ou 0 cada | 1 a 250 | cada um responde a um item registrado; nenhum par com mesma obrigação achado por leitura além dos da seção 4 | manter |

Sobre mutantes: 425 linhas de guarda têm mais de um mutante (510 declarações a mais); 118 linhas são citadas como mortas por 3 ou mais módulos de teste;
**90 mutantes das specs `v0433-integracao*` listam 8 ou 9 módulos cada como matadores** (`tests/test_t1_codigo_sem_teste`, `test_aq5_parecer_novo`, `test_brief_gerar_custo`,
`test_brief_forma_aceita`, `test_selo_e_entrega`, `evals.test_regressao_forma`, `test_erros_no_brief`, `test_conferencia_registrar`, `test_governanca`).
Basta um para matar; a lista larga faz o ciclo de mutantes rodar 9 módulos por mutante. Isso não prova teste redundante (nenhum foi rodado sozinho), mas é onde a medida
de cobertura (lacuna) deve olhar primeiro.

## 4. Remoções propostas, uma por linha, para o dono decidir uma por uma
Cada linha: o teste, a recomendação, o defeito que deixaria de ser pego, o que declaram os mutantes, a medida. "Falhou 10d: 0" vale para todas.
Nenhuma foi aplicada.

| ID | Teste | Recomendação | Defeito que deixaria de ser pego | Mutantes que citam | Medida |
|---|---|---|---|---|---|
| T-1 | `test_achado_teto_doc.AchadoTetoDoc.test_os_dois_modelos_seguem_iguais` | **tirar** (duplicata exata) | nenhum distinto: `test_modelos_citados.test_modelo_de_seguranca_da_raiz_igual_ao_do_template` compara os mesmos dois arquivos, em bytes | nenhum dos dois | 0 falha; <0,1 s |
| T-2 | `test_pergunta_maior_menor` (módulo, 1 teste) | **tirar** | a obrigação de dizer o custo relativo sair da regra `R-DECISAO` ou da skill `modo-iniciante`; a obrigação segue em `test_textos_034.PerguntaMaiorMenor` (âncora e ID `R-DECISAO`), mesma classe e mesmo nome | nenhum | 0 falha; 0,2 s; 4 literais, 3 só em invariante parcial |
| T-3 | `test_modelos_parecer_avisos_2.ModelosDeParecer.test_teto_de_300_diz_que_o_prefixo_nao_conta` | **tirar** | a frase "o prefixo `A<n> (...)` não conta" sumir dos 4 modelos de parecer; o teto em si segue provado em `test_textos_034.ModelosDeParecer.test_teto_de_300_nao_conta_o_prefixo` (comportamento do forge-check) | nenhum | 0 falha; teste de frase (a 0.44.2 pediu âncora e ID) |
| T-4 | `test_modelos_parecer_avisos_2.ModelosDeParecer.test_modelo_de_seguranca_do_forge_avisa_da_neutralidade` | **juntar**: o `assertNotIn("neutralidade")` já está em `test_textos_034...test_modelo_de_seguranca_do_projeto_nao_fala_da_fabrica`; sobra uma frase | a frase "o parecer não cita nome de linguagem" sumir do modelo de segurança da fábrica | nenhum | 0 falha |
| T-5 | `test_aq1_texto.GuardasDoDiff.test_a_secao_citada_existe_no_qa_testing` | **tirar** | o título `## Mutantes declarados nos pedidos de controle` sumir da skill `qa-testing`; **já protegido**: o trecho está em `tests/config.json` (`invariantes`) | nenhum | 0 falha; 1 literal, coberto |
| T-6 | `test_jarvis_nucleo.EtapaSoAposConferirDevelop.test_a_skill_manda_conferir_a_develop_antes_de_abrir_a_etapa` | **juntar**: manter o ponteiro para `conferir-develop.md`, tirar as duas frases | a regra "conferir a develop antes de abrir a etapa" perder a frase; **já protegida** por `invariantes` | nenhum | 0 falha; 2 literais, ambos em invariante |
| T-7 | `test_testes_tocados.NaoEPortao.test_docstring_nao_manda_review_e_qa_rodarem_a_suite_inteira` | **tirar** | a docstring de `bin/forge-testes` voltar a mandar review e QA rodarem a suíte inteira; o teste exige a frase "a suíte inteira fica no pre-push e no CI", **que o F6 vai tornar falsa** | nenhum | 0 falha; vai quebrar com o F6 de qualquer jeito |
| T-8 | `test_pre_push_patch` (módulo, 13 testes) | **tirar, se o dono descartar o patch** `docs/devops/pp1-pre-push.patch` | os dois consertos que o `prepush-unico.patch` já traz (fd da trava e intervalo zero) e a cobertura da catraca no envio leve, que a decisão 7 de 24/11 fechou "sem mudança"; os testes provam um patch ainda não aplicado | nenhum | 0 falha; 9,5 s |
| T-9 | `test_hooks_parecer_pasta`, `test_hooks_parecer_repo`, `test_hook_destino_opaco` (3 módulos, 14 testes) **fora da suíte do CI, mantidos para o mutante**. **Controle de segurança: fixtures de conformidade e de parecer dos hooks** | **juntar** (sai do CI; fica o arquivo), só com decisão do dono | **perde defeito no CI**: os 3 módulos exigem o mínimo de fixtures por família (`minimo`: `pasta-*` 50, `texto-*` 30, `atualiza-*` 5, `heredoc-interpretador-*` 36, `heredoc-dado-*` 10, as `conformidade/<prefixo>-*` do opaco e os padrões do `repo`). As quatro fatias de `test_hooks` rodam `*/*.json` inteiro, mas só com o piso geral (460 de 3.752): uma família inteira (as opaco, as pasta, texto e heredoc) poderia sumir sem teste falhar. Tirar do CI exige antes mover o piso por família para um teste que siga no CI | 171, 42, 151 (os mutantes seguem matando com eles) | 61,7 s de 4.022 s (1,5%); 0 falha. Risco: perder o piso por família das fixtures de controle de segurança dos hooks |
| T-10 | `test_pre_push_ja_no_remoto` (módulo, 3 testes) | **tirar depois do F6**, se o pre-push deixar de rodar suíte | "pular a suíte quando o destino já tem a ref" voltar a rodar a suíte; sem suíte no pre-push, a regra some | nenhum | 0 falha; 27,2 s (o módulo mais caro sem mutante) |

Não são remoção, mas afrouxam e por isso vão ao dono (F-n):
- **F-1** `test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes`: 67 de 222 runs vermelhos. Proposta: não tirar; tirar do PR e rodar no ciclo diário da `develop` (o F6 já manda mutantes saírem do PR). Defeito que deixaria de ser pego no PR: spec de mutante que não casa mais com a fonte. Quem barra no lugar: o ciclo diário, com cartão. Decisão é do dono (afrouxa uma trava no PR).
- **F-2** os 5 índices e mapas (`test_indice_forge`, `test_indice_fixtures`, `test_testes_tocados.Mapa*`, `PesosDaSuite`, `test_reval_delta.Guarda`): falham quando o autor esquece de regenerar. Proposta: a ferramenta regenera no envio e o teste continua conferindo. Não remove teste.

## 5. Testes de tamanho de texto e de forma de mensagem (leitura do código)
- Dos 7.069 testes lidos por AST em classes, **753 (10,7%) só fazem `assertIn`, `assertRegex` ou `assertNotIn`**; 5.160 das 17.875 asserções são de texto literal (29%).
- 195 desses leem arquivo do repositório (documento, skill, modelo); **63 têm frase longa** (4 espaços ou mais) e **29 não falharam nos 10 dias nem têm mutante**.
  Dos 29: 2 estão inteiros em `invariantes` (T-5, T-6); os outros 27 estão sem invariante. Os maiores grupos: `test_jarvis_nucleo` 11, `test_testes_tocados` 3, `test_achado_teto_doc` 2,
  `test_clareza` 2, `test_novo_projeto` 2. Cada um precisa de uma leitura para decidir entre trocar por âncora e ID (a regra da 0.44.2), manter, ou tirar; não os listei um a um aqui porque
  a decisão é por teste e a maioria é o Jarvis, cujo texto é o produto (orçamento do R-BRIEF). Proposta: se o dono quiser, abro a lista dos 27 como lote próprio, dois ou três por pergunta.
- 558 testes conferem texto da saída de ferramenta. Servem de contrato com quem lê (agente, hook, conferente). 554 não falharam nos 10 dias e 177 não têm mutante; não proponho tirar: o custo
  de execução é desprezível (estão nos módulos de comportamento) e o risco é o formato mudar sem aviso ao consumidor.
- Medida: os módulos só de texto e tamanho pesam 29 s de 4.022 s. A economia está em T-9 (61,7 s), no peso de `test_fechar*` e no 3.12 mais 3.14, não em texto.

## 6. Juntar (sem remover teste)
- **J-1** módulos de 1 a 3 testes e 0 mutante num arquivo por área (texto de agente, texto de modelo, texto de skill): `test_permissao_agentes_md`, `test_invariante_gatilho`, `test_pergunta_maior_menor`
  (se T-2 ficar), `test_ambiente_sem_auto_update`, `test_jarvis_n_jar_a`, `test_textos_dono_f7`, `test_textos_dono_f10`, `test_modelos_parecer_avisos_2`, `test_qa_lote_l10`, `test_fechar_tmp`,
  `test_fechar_sha_arvore`, `test_fechar_vars_vazias`. Ganho: menos arquivos e menos `sys.path`; tempo igual. Risco: o histórico de cada item vive no nome do arquivo (os "arquivo próprio do item, para o commit dele se reverter sozinho").
- **J-2** `test_qa_lote_l08/l09/l10`, `test_qa_doutor_034/f8`: nomes de lote, não de obrigação (R-QA pede obrigação nomeada). Renomear por obrigação é mais barato que juntar.
- **J-3** specs de mutante `v0433-integracao*` (90 mutantes, 8 a 9 módulos cada): reduzir a lista de matadores a 1 ou 2 por mutante. Isso corta o custo do ciclo diário sem tirar teste, e é onde o
  F6 mira ("mutantes uma vez por dia").

## 7. Mantidos, com o motivo
Todo o resto. Regra aplicada (`qa-testing`: obrigação, parada, redundância): fica o teste que responde a CA, regra ou item registrado e que não falha pelo mesmo motivo de outro.
Não achei, por leitura e pelas medidas acima, par com a mesma obrigação além de T-1 a T-9. Isso não prova que não haja: a medida que acharia (cobertura por teste, mutante por teste)
não rodou, por ordem do dono. Os 3.854 testes dos 214 módulos que não falharam em 10 dias **não são candidatos por isso**: um teste que não falhou é uma guarda que não foi
acionada, e 20 dos 30 dias não têm o nome do teste.

## 8. Pendências e o que o dono pode pedir depois
- Para fechar a lacuna dos 20 dias e a cobertura: liberar o download de log de job do GitHub (host de armazenamento dos logs) na rede do ambiente, ou rodar a cobertura no CI da `develop` publicando um artefato (E32.1).
- Rodar `bin/forge-mutante --cobertura` e o plano dirigido por teste só depois de o dono liberar uma rodada fora do computador.
- Não há `skip` novo. 20 módulos usam `skipIf`/`skipTest` (pulos do sandbox, já sob o teto de pulados T3); não os toquei.

## 9. Como reproduzir (nada disto roda teste)
1. `gh api repos/rodrigo-isensee/Forge/actions/workflows/ci.yml/runs?created=<dia>..<dia+1>&per_page=100` por dia (o limite é 1.000 por consulta), `actions/runs/<id>/jobs` e
   `check-runs/<job>/annotations` dos jobs `suíte` que falharam; o nome do teste vem da anotação "assercao <modulo.Classe.teste>".
2. `tests/pesos-d4.json` para o peso; `tests/mutantes/*.json` (campo `testes`) para quem cita quem.
3. AST de `tests/test_*.py` na `develop`: teste cujas chamadas `assert*` são todas `assertIn`, `assertRegex`, `assertNotIn` ou `assertNotRegex`, separado por ler ou não arquivo do repositório.
