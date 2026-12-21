versao: 0.47.16

# Auditoria dos testes: juntar, tirar ou manter, uma pergunta por teste (v049 E1.2490)

Autor: qa-engineer. Base `develop` `327441778` (16/12/2026). Fonte das medidas: `docs/avaliacoes/auditoria-testes-2611.md`
(a auditoria de 26-27/11, já na `develop` desde 12/12, E1.1652). Nenhum teste foi removido nem mudado aqui: tirar teste é afrouxar
(`R-DECISAO`), então cada linha termina numa pergunta ao dono, que só o Jarvis faz. A decisão fica no pedido, não nesta página.

## 0. Divergência do brief
O brief manda copiar `docs/qa/auditoria-testes-2611.md` (cópia fora de git, versão de 27/11) para a `develop`. A `develop` já tem a auditoria,
revisada e movida para `docs/avaliacoes/auditoria-testes-2611.md` (v049 E1.1652, 12/12), com correções que a cópia solta não tem (T-9 com o
piso por família como risco de segurança; contagem de runs marcada como "ordem de grandeza"). Copiar a solta traria de volta a versão velha
e uma segunda auditoria no caminho antigo. Não copiei: o que falta, a marca por número e a lista por teste, está aqui. Se o dono quiser mesmo a cópia em `docs/qa/`, é um
`git mv` de uma linha; não faço sem ordem.

## 1. Números conferidos (marca: medido, estimado, não medido)
Idade: as medidas de CI são de 27/11 (19 dias, abaixo dos 28: não re-medi o CI, e a rede deste ambiente não baixa o log de job). As medidas do repositório
re-medi hoje, na `develop` (leitura de arquivo, sem rodar teste).

| Número da auditoria | Marca | Conferência de hoje |
|---|---|---|
| 2.770 runs, 38,6% verdes, 22,7% vermelhos, 38,5% cancelados (28/10 a 27/11) | medido, não reproduzível ao número | a própria auditoria já registra 2.500 em 12/12 para a mesma janela; vale como ordem de grandeza. Janela 21/11 a 21/12 medida em 21/12 (dia a dia, bate com o `total_count`): **6.622 runs, 4.034 verdes (60,9%), 1.499 vermelhos (22,6%), 1.089 cancelados (16,4%)**, medido |
| mediana 10,2 min, p90 19,5 min, máximo 42,8 min de run verde | medido (27/11) | janela 21/11 a 21/12, run verde: **mediana 7,6 min, p90 14,7 min, máximo 76,7 min**, medido (4.034 runs) |
| 341 de 624 vermelhos em teste da suíte; 283 não | medido (27/11) | não refeito |
| 125 testes distintos falharam em 10 dias (de 7.139); 98,2% não falharam | medido para 10 dias; **não medido** para os outros 20 dos 30 | janela nova 21/11 a 21/12 refeita em 21/12 (`auditoria-testes-2611-medida-30d.md`): 246 testes distintos falharam por nome, 237 deles existentes hoje (2,17% de 10.939), **piso medido**: só 568 dos 1.499 vermelhos trazem o nome; os outros 931 seguem **não medido**. "Não falharam": 10.702 (97,8%), **estimado**, teto. A lacuna dos 20 dias fica aberta nos 931 vermelhos sem nome |
| 52% dos 222 runs só em guarda de cadastro; 67 runs em `ConferirTodas` | medido (classificação por nome) | não refeito |
| 258 módulos, 7.139 métodos | medido em 26/11 | **velho: hoje 427 arquivos `tests/test_*.py` e 10.641 métodos de teste** (AST de `tests/`, classes de teste e funções `test*`) |
| 8.269 mutantes em 1.164 specs | medido em 26/11 | **velho: hoje 12.404 mutantes em 1.857 specs** em `tests/mutantes/*.json` |
| 4.022 s de CPU em 261 módulos (`pesos-d4.json`) | medido, com o filtro de módulo | **velho: `pesos-d4.json` foi regravado em 30/11 (366 entradas, 7.425 s somando módulos e chaves de classe)**; a soma de 4.022 s não vale mais como total. Os pesos por módulo abaixo valem de hoje |
| 29 s (0,7%) dos 32 módulos de texto e tamanho | medido em 26/11 | não refeito: o total mudou. Nos pesos de hoje, os módulos de T-1 a T-6 pesam de 0,0 a 0,4 s (pesos-d4.json); test_testes_tocados (T-7) pesa 160,2 s e não é módulo de texto |
| 61,7 s (1,5%) de T-9 | medido em 26/11 | hoje 26,5 + 5,7 + 37,0 = **69,2 s** (medido nos pesos); a fração não recalculei (total mudou) |
| 7.069 testes por AST, 753 só `assertIn`, 63 com frase longa, 29 sem falha e sem mutante | medido (AST) em 26/11 | **velho: o universo cresceu 49%**; não refeito |
| 558 testes de texto de saída, 177 sem mutante | estimado (leitura por AST, sem a execução) | não refeito |
| 3 módulos ~600 s (hooks), ~250 s (controles), 14 módulos | **estimado** (soma de pesos, a própria auditoria diz) | continua estimado |
| "os mutantes não foram rodados"; cobertura por teste | **não medido** | continua não medido (ordem do dono: sem bateria no computador) |

## 2. Uma linha por teste
Estado de hoje de cada item, lido na `develop`. "Mut." é o número de mutantes que citam o teste (não só o módulo). Onde o estado mudou desde 27/11 está dito.

| ID | Teste | Proposta | Motivo (o que ele guarda, o que deixaria de pegar) | Estado hoje | Pergunta ao dono |
|---|---|---|---|---|---|
| T-1 | `test_achado_teto_doc.ParecerCurto.test_os_dois_modelos_seguem_iguais` (a auditoria diz `AchadoTetoDoc`: a classe real é `ParecerCurto`) | tirar | duplicata em bytes de `test_modelos_citados.test_modelo_de_seguranca_da_raiz_igual_ao_do_template`; não deixa defeito sem teste | os dois existem; nenhum mutante cita este teste (o módulo tem 7, de outros testes dele) | Posso tirar este teste, já que `test_modelos_citados` compara os mesmos dois arquivos? Sim ou não. |
| T-2 | módulo `test_pergunta_maior_menor` (1 teste) | tirar | cobra 4 frases literais de `R-DECISAO.md` e da skill `modo-iniciante`; a classe `test_textos_034.PerguntaMaiorMenor` segue com âncora e ID. Perde: só as 3 frases da skill `modo-iniciante` ficam sem guarda; a frase de `R-DECISAO` já é invariante em `tests/config.json:716` e continua guardada | existe, 1 teste, 0 mutante, peso 0,0 s | Posso tirar este módulo, aceitando que as 3 frases da skill `modo-iniciante` deixem de ser guardadas (a de `R-DECISAO` segue invariante; a âncora e o ID continuam)? Sim ou não. |
| T-3 | `test_modelos_parecer_avisos_2.ModelosDeParecer.test_teto_de_300_diz_que_o_prefixo_nao_conta` | tirar | teste de frase nos 4 modelos; o comportamento do teto segue em `test_textos_034.ModelosDeParecer.test_teto_de_300_nao_conta_o_prefixo`. Perde: a frase sumir dos modelos | os dois existem; 0 mutante neste teste | Posso tirar este teste de frase, mantendo o que prova o teto? Sim ou não. |
| T-4 | `test_modelos_parecer_avisos_2.ModelosDeParecer.test_modelo_de_seguranca_do_forge_avisa_da_neutralidade` | juntar (manter 1 frase) | o `assertNotIn("neutralidade")` já está em `test_textos_034...test_modelo_de_seguranca_do_projeto_nao_fala_da_fabrica`; sobra a frase "o parecer não cita nome de linguagem" | os dois existem; 0 mutante neste teste | Posso fundir com o teste de `test_textos_034`, mantendo só a frase que não está lá? Sim ou não. |
| T-5 | `test_aq1_texto.GuardasDoDiff.test_a_secao_citada_existe_no_qa_testing` | tirar | o título `## Mutantes declarados nos pedidos de controle` já é invariante em `tests/config.json` (confirmado: 1 ocorrência no arquivo). Perde: nada distinto | existe; 0 mutante | Posso tirar este teste, já que o invariante em `config.json` guarda o mesmo título? Sim ou não. |
| T-6 | `test_jarvis_nucleo.EtapaSoAposConferirDevelop.test_a_skill_manda_conferir_a_develop_antes_de_abrir_a_etapa` | juntar (manter só o ponteiro para `conferir-develop.md`) | as 2 frases já são invariante; o Jarvis é texto de produto | existe; os 3 mutantes do módulo citam outro teste | Posso reduzir este teste ao ponteiro, tirando as duas frases que o invariante já guarda? Sim ou não. |
| T-7 | `test_testes_tocados.NaoEPortao.test_docstring_nao_manda_review_e_qa_rodarem_a_suite_inteira` | tirar, ou reescrever | exige a frase "a suíte inteira fica no pre-push e no CI". Hoje `bin/forge-testes` ainda a traz (linha 82), mas o envio é leve (ENVIO-LEVE: o pre-push não roda teste sem opt-in): **a frase já é falsa, não só vai ficar** | existe, `test_testes_tocados.py:1223`; o módulo tem 202 mutantes, nenhum neste teste | A frase da docstring ("a suíte inteira fica no pre-push e no CI") está desatualizada. Posso tirar o teste, ou prefere corrigir a docstring e trocar a frase exigida? |
| T-8 | módulo `test_pre_push_patch` (hoje 12 testes, a auditoria dizia 13) | tirar só se o dono descartar `docs/devops/pp1-pre-push.patch` | prova um patch não aplicado; `patches/prepush-unico.patch` existe agora no repositório (a auditoria o citava sem achá-lo em `docs/devops`) | existe; 0 mutante; peso 5,7 s (era 9,5 s) | O patch `pp1-pre-push.patch` será aplicado ou descartado? Se descartado, posso tirar o módulo `test_pre_push_patch` inteiro? Só sai se o dono descartar o patch PP1; a classe `CoberturaDaCatraca` só sai nessa mesma condição. |
| T-9 | `test_hooks_parecer_pasta`, `test_hooks_parecer_repo`, `test_hook_destino_opaco` (3 módulos, hoje 14 testes) | **manter no CI** (a auditoria revisada já recomenda juntar só com decisão do dono) | guardam o mínimo de fixtures por família dos hooks de controle de segurança; as fatias de `test_hooks` têm só o piso geral. Tirar do CI sem antes mover o piso por família deixa sumir uma família inteira sem teste falhar | `testes_fora_do_ci` em `tests/config.json` continua `{}` (não aplicado); mutantes 171, 42, 151; peso 69,2 s | Posso tirar os 3 módulos do CI (ficam para o mutante), com um teste novo que guarde o piso por família no CI? Ou mantém tudo como está? |
| T-10 | módulo `test_pre_push_ja_no_remoto` (hoje 2 testes, a auditoria dizia 3) | manter por ora, decidir depois | "pular quando o destino já tem a ref" continua no hook (`ja_no_remoto`, saída 0 antes da suíte); a suíte local virou opt-in, mas o ramo ainda roda no opt-in e no `--suite`. É o módulo mais caro sem mutante (23,4 s) | existe; 0 mutante; peso 23,4 s (era 27,2 s) | O pre-push com suíte local (opt-in) fica? Se for descartado, posso tirar este módulo? |

Fora da lista de remoção, afrouxam e também vão ao dono:
| ID | Teste | Proposta | Motivo | Estado hoje | Pergunta ao dono |
|---|---|---|---|---|---|
| F-1 | `test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` | manter; tirar do PR e rodar no ciclo diário | maior causa de vermelho (67 de 222 runs); defeito que deixaria de pegar no PR: spec que não casa com a fonte | existe; o módulo `test_forge_mutante` tem 454 mutantes e peso 163,6 s | Posso tirar este teste do PR e deixá-lo só no ciclo diário da `develop` (cartão se falhar)? Sim ou não. |
| F-2 | os 5 índices e mapas (`test_indice_forge`, `test_indice_fixtures`, `test_testes_tocados.Mapa*`, `PesosDaSuite`, `test_reval_delta.Guarda`) | manter; a ferramenta regenera no envio | só o autor esquecer de regenerar; não remove teste | não verificado hoje | Posso pedir à ferramenta de envio que regenere esses índices antes do teste conferir? (não remove teste) |

## 3. Não coberto por linha: os 27 testes de frase
A auditoria (seção 5) conta 29 testes de frase longa sem falha e sem mutante, 2 já em T-5 e T-6; os outros 27 **não estão listados um a um** na
fonte, e esta página não os inventa (os grupos: `test_jarvis_nucleo` 11, `test_testes_tocados` 3, `test_achado_teto_doc` 2, `test_clareza` 2,
`test_novo_projeto` 2). Para listá-los, uma AST nova sobre os 427 arquivos de hoje: lote próprio, a pedido do dono (a pergunta ao dono: quer esse lote?).
Também ficam de fora J-1 e J-2 (juntar e renomear módulos, sem tirar teste) e J-3 (reduzir a lista de matadores das specs `v0433-integracao*`):
não removem teste e vão como cartão, não como pergunta de remoção.

## 4. O que não foi feito
- Nenhum teste rodado, nenhum mutante rodado, nenhum teste removido ou alterado (ordem do dono: sem bateria no computador). Os números da seção 1 vêm de leitura de arquivo.
- CI de 27/11 não refeito (19 dias, abaixo do prazo de 28) e a rede do ambiente não baixa log de job; a lacuna dos 20 dias sem nome de teste continua.
