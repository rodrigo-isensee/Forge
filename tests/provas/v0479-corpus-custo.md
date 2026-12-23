# Provas: v0479-corpus-custo, volta única (v0478 E41.5)

Conserto dos achados A1 e A2 do review (08db4eab) e do QA (de45abb0) no head b953cd45. Máquina do autor: 12 núcleos,
Python 3.12.3, tmp `/tmp/claude-0` (2 níveis), 234 variáveis no ambiente do hook. Logs brutos em
`~/.forge-contrib/tmp/e415/`; aqui vão as linhas que provam.

## A1: a CPU do Python do hook vira passo contado

O `sitecustomize` do contador liga `sys.monitoring` (só com as variáveis do contador no ambiente do teste) e conta, no
código do repositório, cada chamada (Python ou C), cada função que começa e cada salto para trás (volta de laço).

Fontes de variação achadas e tiradas, por diagnóstico por função (dois lotes iguais comparados):
- `HOME` de quem roda: o `forge-check` lia os 6535 briefs de `~/.forge-contrib/docs/briefs` (cerca de 20 milhões de
  passos, e o CI não os tem; os subprocessos iam de 4631 a 4633). O hook contado roda com `HOME` numa pasta vazia.
- Casos com `prazo_de_producao` (OT1, OT2): andam até o prazo, quanto a máquina deixa (até 860 mil passos de diferença
  entre rodadas). A entrada principal deles roda sem os passos do interpretador.
- Profundidade do tmp: 460 passos por nível (o hook sobe as pastas-mãe). Medido: 2 níveis 5860121, 3 níveis 5860581,
  6 níveis 5861961 (exato, 4 x 460). O teto acerta pela profundidade de quem roda.
- Tamanho do ambiente: o `git` do `forge-check` copia o ambiente variável por variável. Com 1 variável a mais
  (`PYTHONPYCACHEPREFIX`, do `forge-mutante`): 5869383, 9262 a mais (2 x 4631). O teto acerta pelo número de variáveis
  que o hook viu.
- Sem efeito: o comprimento do tmp (`/tmp/claude-0/e415a` e um de 62 caracteres deram 5860581 os dois) e a profundidade
  do clone do Forge (5 e 7 níveis deram 5860121).

Sonda S1 do review (`sum(range(20000000))` depois de `hook = Hook(nome)`), no código final, lote inteiro:
- `TRABALHO {"ambiente": 234, "execucoes": 557, "interpretador": 5861227, "sono": 0, "subprocessos": 4631}`
- `EXCESSOS ["5861227 interpretador, acima do teto de 5860121 (medida 5860121 mais o ruído 0)"]` · FAILED

O que fica fora: o trabalho de dentro de uma chamada C que já existia (a regex que ficou catastrófica no motor `re`, o
mesmo `sum` sobre um iterável maior) não vira passo; vira passo a chamada a mais e a volta de laço a mais.

## A2: teto dos subprocessos na medida mais o ruído

Teto: 4631 + 0 (era 10 por execução, 5570). Sonda S2 do review (um `git --version` a mais em cada decisão), lote inteiro:
- `TRABALHO {"ambiente": 234, "execucoes": 557, "interpretador": 5861227, "sono": 0, "subprocessos": 5188}`
- `EXCESSOS ["5188 subprocessos, acima do teto de 4631 (medida 4631 mais o ruído 0)", "5861227 interpretador, acima do teto de 5860121 (medida 5860121 mais o ruído 0)"]` · FAILED

No teste de unidade, `test_um_acima_do_teto_reprova` cobre a medida mais 1 e a medida mais 557 dos dois.

## Rodadas sob carga (12 laços `while :; do :; done`), commit 67c1ce6c, cópia limpa

- rodada 1 · rc=0 · TRABALHO {"ambiente": 234, "execucoes": 557, "interpretador": 5860121, "sono": 0, "subprocessos": 4631} EXCESSOS []  · relógio 210 s · carga 27.84
- rodada 2 · rc=0 · TRABALHO {"ambiente": 234, "execucoes": 557, "interpretador": 5860121, "sono": 0, "subprocessos": 4631} EXCESSOS []  · relógio 206 s · carga 4.08
- rodada 3 · rc=0 · TRABALHO {"ambiente": 234, "execucoes": 557, "interpretador": 5860121, "sono": 0, "subprocessos": 4631} EXCESSOS []  · relógio 222 s · carga 23.00
- rodada 4 · rc=0 · TRABALHO {"ambiente": 234, "execucoes": 557, "interpretador": 5860121, "sono": 0, "subprocessos": 4631} EXCESSOS []  · relógio 221 s · carga 7.98
- rodada 5 · rc=0 · TRABALHO {"ambiente": 234, "execucoes": 557, "interpretador": 5860121, "sono": 0, "subprocessos": 4631} EXCESSOS []  · relógio 206 s · carga 3.52
- rodada 6 · rc=0 · TRABALHO {"ambiente": 234, "execucoes": 557, "interpretador": 5860121, "sono": 0, "subprocessos": 4631} EXCESSOS []  · relógio 196 s · carga 26.83
- rodada 7 · rc=0 · TRABALHO {"ambiente": 234, "execucoes": 557, "interpretador": 5860121, "sono": 0, "subprocessos": 4631} EXCESSOS []  · relógio 209 s · carga 3.60
- rodada 8 · rc=0 · TRABALHO {"ambiente": 234, "execucoes": 557, "interpretador": 5860121, "sono": 0, "subprocessos": 4631} EXCESSOS []  · relógio 197 s · carga 25.33
- rodada 9 · rc=0 · TRABALHO {"ambiente": 234, "execucoes": 557, "interpretador": 5860121, "sono": 0, "subprocessos": 4631} EXCESSOS []  · relógio 190 s · carga 6.20
- rodada 10 · rc=0 · TRABALHO {"ambiente": 234, "execucoes": 557, "interpretador": 5860121, "sono": 0, "subprocessos": 4631} EXCESSOS []  · relógio 196 s · carga 1.91

Ruído medido: 0 nos subprocessos e 0 nos passos (as 10 iguais). Antes do `HOME` vazio e da exclusão do prazo, com o
contador inicial (8 rodadas do mesmo laço, head de45abb0 com a árvore de trabalho): passos de 28843978 a 30050770 e
subprocessos de 4631 a 4633, por isso as duas exclusões.

## Mutantes (`bin/forge-mutante`, as 4 specs, rev 67c1ce6c, rc=0; M29 na rev 6aafad01, rc=0)

- M1 · morreu · tests/apoio_volta_unica.py:329
- M2 · morreu · hooks/_comum.py:2872
- M3 · morreu · tests/apoio_volta_unica.py:243
- M4 · morreu · tests/apoio_volta_unica.py:257
- M5 · morreu · tests/apoio_volta_unica.py:259
- M6 · morreu · tests/apoio_volta_unica.py:325
- M7 · morreu · tests/apoio_volta_unica.py:147
- M8 · morreu · tests/apoio_volta_unica.py:151
- M9 · morreu · tests/apoio_volta_unica.py:151
- M10 · morreu · tests/apoio_volta_unica.py:218
- M11 · morreu · tests/apoio_volta_unica.py:138
- M12 · morreu · tests/apoio_volta_unica.py:257
- M13 · morreu · tests/apoio_volta_unica.py:158
- M14 · morreu · tests/apoio_volta_unica.py:162
- M15 · morreu · tests/apoio_volta_unica.py:166
- M16 · morreu · tests/apoio_volta_unica.py:170
- M17 · morreu · tests/apoio_volta_unica.py:170
- M18 · morreu · tests/apoio_volta_unica.py:245
- M19 · morreu · tests/apoio_volta_unica.py:249
- M20 · morreu · tests/apoio_volta_unica.py:219
- M21 · morreu · tests/apoio_volta_unica.py:327
- M22 · morreu · tests/apoio_volta_unica.py:213
- M23 · morreu · hooks/_comum.py:2872
- M24 · morreu · hooks/_comum.py:2872
- M25 · morreu · hooks/_comum.py:2872
- M26 · morreu · tests/apoio_volta_unica.py:240
- M27 · morreu · tests/apoio_volta_unica.py:241 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
- M28 · morreu · tests/apoio_volta_unica.py:252
- M29 · morreu · tests/apoio_volta_unica.py:220

M23 é a sonda S1, M24 a S2 e M25 um laço de 1000 voltas por decisão. Cobertura (`--cobertura --base ef186de8`):
nenhuma condição sem mutante, rc=0.

## Medida nova depois da develop (v0478 E41.10)

A integração da develop (004ce869 em 8dee4328 e cf097822 em 686a6e9e) mudou código que o hook roda; mesma máquina,
Python 3.12.3, tmp a 2 níveis, 234 variáveis, subprocessos e execuções iguais:
- head 686a6e9e: `{'execucoes': 557, 'subprocessos': 4631, 'sono': 0, 'interpretador': 5893967, 'ambiente': 234}` · FAILED contra o teto de 5860121
- o mesmo head com `hooks/agentes.py`, `hooks/conformidade.json` e sem `hooks/_json_raso.py` (como em 8dee4328): `interpretador 5862452` (2331 do `hooks/_comum.py` e do `forge-check` da primeira integração; 31515 do `hooks/agentes.py` da segunda)
- medida nova: 5893967, ruído 0; com ela, `python3 -m unittest tests.test_hooks_volta_corpus` deu 33 testes OK, rc=0 (o teto é a medida exata: um passo a mais reprova)

## Medida nova do v0479-entrega-parecer-mesclado (v0478 E50.25)

O CI do PR #734 (run 44820187609, parte 2/5, Python 3.12) reprovou o teto: `interpretador 4960049` contra 4958965 (tmp a
3 níveis, 133 variáveis), 1084 passos acima. Mesma máquina da medida anterior, Python 3.12.3, tmp a 2 níveis, 234
variáveis, head 42d380a1:
- `{'execucoes': 557, 'subprocessos': 4631, 'sono': 0, 'interpretador': 5895051, 'ambiente': 234}` · FAILED contra o teto de 5893967 (os mesmos 1084 passos do CI)
- medida nova: 5895051, ruído 0; subprocessos e execuções iguais
- autorização (v0478 E50.27): o teto subiu +1084 passos (0,02%), autorizado pelo dono em 20/11 19:09 só para este item
  (DECISÃO DO DONO no pedido v0478), não precedente; o índice `docs/hooks-fixtures.md` já confere

## Teto do E51 (v0478 E51.27)

Autorizado pelo dono em 20/11 às 19:55 (+2168 passos, só para o E51; DECISÃO DO DONO no pedido v0478). Mesma máquina,
Python 3.12.3, tmp a 2 níveis, 234 variáveis, head 12e3b7bc:
- `{'execucoes': 557, 'subprocessos': 4631, 'sono': 0, 'interpretador': 5896135, 'ambiente': 234}` · FAILED contra o teto de 5893967 (+2168, igual ao CI: 4961133 contra 4958965)
- medida nova: 5896135, ruído 0

## Soma do E50 e do E51 (v0478 E51.30)

O E50 entrou na develop (#734, f96ede50) com o teto em 5895051 (+1084); o E51 media 5896135 (+2168), cada um sobre
5893967. Com a develop mesclada na branch do E51, mesma máquina, Python 3.12.3, tmp a 2 níveis, 234 variáveis,
`python3 -m unittest tests.test_hooks_volta_corpus`:
- `{'execucoes': 557, 'subprocessos': 4631, 'sono': 0, 'interpretador': 5897219, 'ambiente': 234}` · FAILED contra o teto de 5895051 da develop
- medida nova: 5897219, ruído 0; total sobre 5893967: +3252 passos (1084 + 2168, sem passo a mais da junção)
- autorizações do dono, cada uma só para o seu item e não precedente (DECISÃO DO DONO no pedido v0478): E50 +1084 em
  20/11 às 19:09; E51 +2168 em 20/11 às 19:55. O total fica abaixo de +3300, o limite do aviso pedido pelo dono

## E63.1 (v0478, CONFORMIDADE-SEGURANCA)

Os três cartões do `hooks/conformidade.py` (pedido e brief da pasta de controle só do jarvis, escrita no índice,
envio com parte vinda de substituição), sobre a develop d4f0b10a. Mesma máquina, Python 3.12.3, tmp a 2 níveis, 234
variáveis, `python3 -I -m unittest discover -s tests -p test_hooks_volta_corpus.py -k test_corpus_nos_dois_hooks`:
- base (o `hooks/conformidade.py` da d4f0b10a): `interpretador` 5897219, igual ao teto
- primeira versão dos cartões: `{'execucoes': 557, 'subprocessos': 4637, 'sono': 0, 'interpretador': 5975100, 'ambiente': 234}` (+77881, 1,32%; +6 subprocessos): acima de 0,1%, refeita
- com os filtros baratos (o `ls-files` só para pasta, curinga ou magia; o `in` do texto antes das chamadas; o marcador crítico numa chamada só): `{'execucoes': 557, 'subprocessos': 4631, 'sono': 0, 'interpretador': 5902634, 'ambiente': 234}`
- por cartão, cada um desligado sobre a versão final: escrita no índice +320, envio com substituição +4630 (medidas de uma rodada intermediária), o resto no pedido e brief da pasta de controle
- medida nova: 5902634 (+5415 passos, 0,092%), ruído 0 em duas rodadas; abaixo de 0,1%: o time decide com a confirmação escrita da segurança (brief v0478-tech-lead-481)

## E63.5 (v0478, volta única dos portões da trilha)

Os achados A1 a A9 da segurança (E63.3) e A1 a A4 do QA (E63.4) no head 6c0b0f03. Mesma máquina, Python 3.12.3, tmp a
2 níveis, 234 variáveis, o mesmo comando, só o `hooks/conformidade.py` trocado em cada rodada:
- base (o da d4f0b10a): `interpretador` 5897219; head 6c0b0f03: 5902634 (os dois iguais às medidas anteriores)
- primeira versão da volta: `{'execucoes': 557, 'subprocessos': 4631, 'sono': 0, 'interpretador': 5906031, 'ambiente': 234}` (+8812 sobre a base, 0,149%): acima de 0,1%, refeita
- por parte, desligada sobre a primeira versão: conjuntos e regex novos no carregamento do módulo cerca de +2800 (uma chamada por execução: 557 execuções), o shell que lê a entrada +335, o filtro barato +304, o `*` da política no texto +78, o `xargs git` +18; a pasta do controle, o `reset` e o `--git-dir` 0 no corpus
- com os conjuntos literais (sem chamada no carregamento), a regex da pasta do controle compilada só quando a pasta corrente é o controle, o `in` do programa antes de chamar a função do shell, o `stdin` no filtro no lugar de `/dev/` (o `2>/dev/null` passava o filtro) e o fim do caminho com `*` antes da busca: `{'execucoes': 557, 'subprocessos': 4631, 'sono': 0, 'interpretador': 5902697, 'ambiente': 234}`
- o conserto do `bash < arquivo` (a fixture `e51-wt-bash-entrada-de-arquivo-libera`, com o `any` só quando há redireção) mediu de novo 5902697 em duas rodadas
- medida nova: 5902697, ruído 0 em cinco rodadas; +63 sobre o head 6c0b0f03; total sobre 5897219: +5478 passos (0,093%), abaixo de 0,1%

## E63.9 (v0478, segunda volta única da trilha)

Os achados A1 do review (E63.6) e A12 e A13 da segurança (E63.7) no head e48a2e60. Mesma máquina, Python 3.12.3, tmp a
2 níveis, 234 variáveis, `test_corpus_nos_dois_hooks` instrumentado só para imprimir a contagem, cada árvore por
`git archive`:
- base d4f0b10a: `{'execucoes': 557, 'subprocessos': 4631, 'sono': 0, 'interpretador': 5897219, 'ambiente': 234}`
- head 37fccab8 e de novo no 02589206 (com o nome atribuído no alvo da entrada): `{'execucoes': 557, 'subprocessos': 4631, 'sono': 0, 'interpretador': 5902697, 'ambiente': 234}`
- igual ao e48a2e60 (+0): a exceção da cópia de `wt/` só roda no `controle_no_texto` da `GuardaDaProva` (o corpus não
  chega lá), as regex novas são textos compilados só no uso, e o `help.autocorrect` entrou na tupla do `startswith` que já
  existia; total sobre 5897219: +5478 passos (0,093%), abaixo de 0,1%, e `MEDIDA_DO_CORPUS` segue a mesma

## E63.13 (v0478, terceira volta da trilha)

Os achados A16 e A17 da segurança (E63.11) sobre o head 0f4facab. Mesma máquina, Python 3.12.3, tmp `/tmp/claude-0`,
233 variáveis, `test_corpus_nos_dois_hooks` instrumentado só para imprimir a contagem (o `custo.py` das sondas da
segurança), a base e o 0f4facab por `git archive`:
- base d4f0b10a: `{'execucoes': 557, 'subprocessos': 4631, 'sono': 0, 'interpretador': 5887957, 'ambiente': 233}`
- head 0f4facab: `{'execucoes': 557, 'subprocessos': 4631, 'sono': 0, 'interpretador': 5893435, 'ambiente': 233}`
- volta nova (árvore de trabalho com o conserto): `{'execucoes': 557, 'subprocessos': 4631, 'sono': 0, 'interpretador': 5893435, 'ambiente': 233}`
- +0 sobre o 0f4facab: a regex nova é texto compilado só no uso, e a `GuardaDaProva.bash` e o `sem_copia_de_wt` não rodam
  no corpus; os absolutos daqui diferem dos de antes (233 variáveis), a diferença não: +5478 sobre a base, 0,093% sobre
  5897219 (5478 / 5897219) e sobre 5887957; abaixo de 0,1%, e `MEDIDA_DO_CORPUS` segue a mesma

## C1b-3 (v0481 E45.13 e E45.19, pasta de controle do Forge com quem vazio)

A entrada nova da pasta de controle em `hooks/conformidade.json` e a linha em `CAMINHOS_DO_CONTROLE` do
`hooks/conformidade.py` (PR #940, head 0bad4b32, base develop 50e5b609):
- CI do #940 (run 46028204382, suíte Python 3.12, parte 4/5): `test_corpus_nos_dois_hooks` reprovou com o
  `interpretador` 865 passos acima do teto de 5902697 (0,015%); subprocessos e execuções dentro do teto
- máquina do autor, outra que a das medidas acima (Python 3.12.3, tmp `/tmp/claude-0` a 2 níveis, 237 variáveis, 4508
  subprocessos; absolutos não comparáveis ao teto), cada árvore por `git archive`, o teste instrumentado só para
  imprimir a contagem: base 50e5b609 `{'execucoes': 557, 'subprocessos': 4508, 'sono': 0, 'interpretador': 5894127, 'ambiente': 237}`;
  head 0bad4b32 `{'execucoes': 557, 'subprocessos': 4508, 'sono': 0, 'interpretador': 5905764, 'ambiente': 237}`
- medida nova: 5903562 (5902697 + 865, a do CI), ruído 0; total sobre 5897219: +6343 passos (0,108%), acima de 0,1%
- autorização (v0481 E45.19): o dono autorizou o custo a mais da proteção em 27/11 às 14:11 (+865 passos, acumulado
  +0,108%; DECISÃO DO DONO no pedido v0481), só para este item e não precedente; a prova do teto novo é o CI do PR no
  head, com a parte 4/5 verde

## C1b-3 com o #938 (v0481 E45.30)

Com a develop (o #938, 319a968d) mesclada no #940 (head 4f6fd019, E45.29):
- CI do #940 (run 46049072145, suíte Python 3.12, parte 4/5): `test_corpus_nos_dois_hooks` reprovou com
  `{'execucoes': 557, 'subprocessos': 4508, 'sono': 0, 'interpretador': 4971301, 'ambiente': 133}` contra o teto de
  4968560 (+2741 passos); subprocessos e execuções dentro do teto
- medida nova: 5906303 (5903562 + 2741, a do CI), ruído 0; total sobre 5897219: +9084 passos (0,154%)
- autorização (v0481 E45.30): o dono autorizou o total de 0,154% em 27/11 às 15:39 (DECISÃO DO DONO no pedido v0481)
  e deu ao time a decisão até 0,5% no total sobre 5897219, registrando cada aumento aqui; acima disso, pergunta ao dono.
  Cartão para reduzir o custo do hook depois do F1. A prova do teto novo é o CI do PR no head, com a parte 4/5 verde

## C1b-3 com a develop em e950baeb (v0481 E45.68)

Com a develop mesclada no #940 (head e950baeb, sem conflito):
- CI do #940 (run 46113149896, suíte Python 3.12, parte 4/5): `test_corpus_nos_dois_hooks` reprovou com o
  `interpretador` em 4962285 contra o teto de 4962039 (+246 passos); subprocessos e execuções dentro do teto
- medida nova: 5906549 (5906303 + 246, a do CI), ruído 0; total sobre 5897219: +9330 passos (0,158%)
- decisão do time (v0481 E45.68): abaixo do limite de 0,5% no total que o dono deu ao time em 27/11 às 15:39
  (DECISÃO DO DONO no pedido v0481). A prova do teto novo é o CI do PR no head, com a parte 4/5 verde

## Ambiente fixo (v0481 E45.73, teto uma vez só para o #940 e o #944)

O run 46134894622 do #940 (head 51815962, CI no merge com a develop 1ced5c09, o #952) reprovou com
`{'execucoes': 557, 'subprocessos': 4508, 'sono': 0, 'interpretador': 4973152, 'ambiente': 133}` contra o teto de
4971547. O acerto por variável (`PASSOS_POR_VARIAVEL_POR_SUBPROCESSO` x 4631) dava 9262 passos por variável, e a
inclinação real é 2 x 4508 = 9016 (máquina do autor, mesmo código, 242 e 243 variáveis no teste: 5910356 e 5919372; 252:
6000516, +90160): o teto andava com o número de variáveis do runner, não com o código.
- correção: o contador completa o ambiente do hook (só o dele; os filhos herdam) até 256 variáveis
  (`FORGE_TESTE_TRABALHO_AMBIENTE`), anota esse número, e outro número é excesso; o acerto por variável sai
- máquina do autor (Python 3.12, tmp `/tmp/claude-0` a 2 níveis), árvore 51815962 com a develop 1ced5c09 mesclada,
  o lote do corpus com 242, 243 e 137 variáveis no teste (log sem edição):
  - {'execucoes': 557, 'subprocessos': 4508, 'sono': 0, 'interpretador': 6081660, 'ambiente': 256}
  - {'execucoes': 557, 'subprocessos': 4508, 'sono': 0, 'interpretador': 6081660, 'ambiente': 256}
  - {'execucoes': 557, 'subprocessos': 4508, 'sono': 0, 'interpretador': 6081660, 'ambiente': 256}
- medida nova: 6081660 com 256 variáveis e tmp a 2 níveis; no CI (tmp a 3 níveis, pelo teto de 4971547 do run) o
  teto é 6082120. Ruído 0
- aumento do código: o teto anterior (5906549) saiu do run 46113149896 (e950baeb, 132 variáveis, 4962285); o mesmo
  código com 133 dá 4962285 + 9016 = 4971301, e o run 46134894622 deu 4973152: +1851, o código da develop nova
  (o #948, a 0.48.0 e o #952) com o #940. Total sobre 5897219: +11181 passos (0,190%)
- decisão do time (v0481 E45.73): abaixo de 0,5% no total, o limite que o dono deu ao time em 27/11 às 15:39 (DECISÃO
  DO DONO no pedido v0481); correção única para o #940 e o #944 (ordem do dono 28/11 07:20, item 1). A prova do teto
  novo é o CI do PR no head, com a parte 4/5 verde

## C1b-2 (v0481 E45.44, o #944 com a develop em ed6e6dbf)

O código do #944 (C1b-2: `bin/forge_pareceres.py` pela cópia e a guarda dormente do parecer de item) com a develop
em ed6e6dbf (o #940 e o #956) mesclada, no teto do "Ambiente fixo" (6081660):
- máquina do autor (Python 3.12, tmp a 2 níveis), `python3 -m unittest tests.test_hooks_volta_corpus`, log sem edição:
  - `'6089793 interpretador, acima do teto de 6081660 (medida 6081660 mais o ruído 0)'`
  - `{'execucoes': 557, 'subprocessos': 4510, 'sono': 0, 'interpretador': 6089793, 'ambiente': 256}`, em 556 casos
- a mesma contagem (+8133) que o autor mediu às 09:3x do mesmo dia: o contador é determinístico
- medida nova: 6089793 (+8133, 0,138% sobre 5897219); total sobre 5897219: +11181 + 8133 = +19314 passos (0,328%)
- decisão do dono em 28/11 às 10:06 (opção A, DECISÃO DO DONO no pedido v0481): o #944 sobe o teto só o que o código
  dele mede, dentro de 0,5%. Os subprocessos (4510) seguem abaixo do teto de 4631 e não mudam
- remedido com a develop em c11e3809 (o #947 e o #957 mesclados), no teto 6081660, log sem edição:
  `{'execucoes': 557, 'subprocessos': 4510, 'sono': 0, 'interpretador': 6089793, 'ambiente': 256}`, em 556 casos;
  a mesma medida: o #947 e o #957 não somam passo ao corpus, e o teto segue 6089793
- remedido com a develop em ae194fa9 (o #958 mesclado), no teto 6081660, log sem edição:
  `{'execucoes': 557, 'subprocessos': 4510, 'sono': 0, 'interpretador': 6089793, 'ambiente': 256}`, em 556 casos;
  a mesma medida: o #958 não soma passo ao corpus, e o teto segue 6089793 (+19314 sobre 5897219, 0,328%)

## C3 volta 1 (v0481 E45.88, o #964 sobre a base d056c2ca)

A volta 1 do C3 extrai a escolha CONFERENCIA-DOIS-PEDIDOS do `pedido_da_conferencia` em `escolha_dos_briefs` (A2 do
review 264da84: uma fonte só com o `parecer pedido`); cada chamada soma 2 passos (a chamada e o início da função):
- máquina do autor (Python 3.12, tmp a 2 níveis), `python3 -m unittest tests.test_hooks_volta_corpus`, log sem edição:
  - `'6089985 interpretador, acima do teto de 6089793 (medida 6089793 mais o ruído 0)'`
  - `{'execucoes': 557, 'subprocessos': 4510, 'sono': 0, 'interpretador': 6089985, 'ambiente': 256}`, em 556 casos
- o head anterior (264da842), na mesma máquina e na mesma rodada: `test_corpus_nos_dois_hooks` OK no teto 6089793; a
  diferença é só a da volta
- medida nova: 6089985 (+192, 0,003% sobre 5897219); total sobre 5897219: +19314 + 192 = +19506 passos (0,331%)
- decisão do time (tech-lead, autor da volta), abaixo de 0,5% no total, como a autorização do dono de 27/11 às 15:39
  permite registrando cada aumento; os subprocessos (4510) seguem abaixo do teto de 4631

## SEG-GIT-NEUTRO-UNICO (v048 E14.184, a branch melhoria/v048-git-neutro sobre a develop em 9aace7c8)

O `git()` único do `forge-check` passa a ler, uma vez por pasta no processo, as chaves de filtro da config (`git config
--get-regexp`) antes dos subcomandos que podem passar conteúdo pelos filtros (G1 do levantamento de git fora do sandbox,
alta e explorável); os da lista `GIT_SEM_FILTRO` não leem. Cada leitura soma a chamada do `subprocess.run`, a do `split`,
a volta do laço e a chamada e o início de `git_sem_filtros`:
- máquina do autor (Python 3.12, tmp a 2 níveis), `python3 -m unittest tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`:
  - a develop em 9aace7c8, com o teto de subprocessos posto em 1 só para ler a contagem:
    `{'execucoes': 557, 'subprocessos': 4510, 'sono': 0, 'interpretador': 6089985, 'ambiente': 256}`
  - esta branch: `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 6090474, 'ambiente': 256}`
- medida nova: 6090474 (+489, 0,008% sobre 5897219); total sobre 5897219: +19506 + 489 = +19995 passos (0,339%)
- decisão do time (tech-lead, autor), abaixo de 0,5% no total, como a autorização do dono de 27/11 às 15:39 permite
  registrando cada aumento; os subprocessos (4607, +97 leituras da config) seguem abaixo do teto de 4631

### SEG-GIT-NEUTRO-UNICO, volta 1 (v048 E14.270, a branch sobre a develop em 62d6f42f)

O CI do head 86cfe853 (run 46244626109, parte 4/5) mediu 6092098 contra o teto 6090934 (a medida 6090474 mais os 460
de um nível a mais do tmp no runner). A sobra, 1164 = 97 leituras x 12 passos, é o laço por chave: a config do sistema do
runner tem os 4 `filter.lfs.*` (clean, smudge, process, required), que a máquina do autor não tem, e cada chave somava 3
passos (duas chamadas e a volta do laço). A volta 1 monta as opções com duas trocas do `re` sobre os nomes
(`--name-only`), sem laço em Python: o custo por leitura não muda com as chaves da máquina, e a medida local vale no CI.
Os drivers de merge, a assinatura e o transporte (A1, A4 e A5 da segurança) não somam chamada (constantes e o mesmo
`re.sub`).
- máquina do autor (Python 3.12, tmp a 2 níveis), o mesmo teste, com o teto do interpretador posto em 1 só para ler a
  contagem, cada árvore exportada por `git archive`:
  - a develop em 62d6f42f: `{'execucoes': 557, 'subprocessos': 4510, 'sono': 0, 'interpretador': 6089985, 'ambiente': 256}`
  - o head anterior 86cfe853: `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 6090474, 'ambiente': 256}`
  - esta volta: `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 6090571, 'ambiente': 256}`
- medida nova: 6090571 (+586 sobre a develop, 0,010% sobre 5897219; +97 sobre o head anterior, 1 por leitura, a
  segunda troca do `re`); total sobre 5897219: +19506 + 586 = +20092 passos (0,341%); no CI, esperado 6091031 (+460)
- decisão do time (tech-lead, autor), abaixo de 0,5% no total, como a autorização do dono de 27/11 às 15:39 permite
  registrando cada aumento; os subprocessos (4607) seguem abaixo do teto de 4631

## MERGE-SO-MERGE-COMMIT-NA-DEVELOP (v048 E14.306, o #1009 com a develop em 31ddb406)

O hook `parecer` passa a ler o método do `gh pr merge` (`metodos_do_merge`) e a conferir a base (`so_merge_commit`):
o carregamento do módulo soma as definições novas (o `import sys`, as constantes, a lista `AVISOS` e as duas funções)
em cada uma das 557 execuções do hook no corpus (cerca de 4 passos por execução), e os `gh pr merge` do corpus somam a
leitura dos argumentos. Os subprocessos não mudam.
- máquina do autor (Python 3.12, tmp a 2 níveis), `python3 -m unittest
  tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`, log sem edição:
  - a develop em 31ddb406 (árvore por `git archive`, teto do interpretador posto em 1 só para ler a contagem):
    `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 6090571, 'ambiente': 256}`
  - o head da branch com a develop em 31ddb406 mesclada (6def8487), no teto 6090571:
    `'6092831 interpretador, acima do teto de 6090571 (medida 6090571 mais o ruído 0)'`
    `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 6092831, 'ambiente': 256}`, em 556 casos
- a mesma diferença (+2260) que o review, o QA e a segurança mediram no d08bfc54 sobre a base 1bc33680 (6092245 contra
  6089985): o custo é só o da mudança; no CI, com um nível a mais do tmp, esperado 6093291 (+460), o valor que o CI
  mediu no d08bfc54 (parte 4/5)
- sondas da 1ª rodada (44afdc4) que provaram o bloqueante, hoje OK com a medida nova:
  - review S2: `python3 -m unittest tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks` no d08bfc54
  - segurança S2: python3 -m unittest tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks (head d08bfc54)
  - segurança S3: o mesmo teste na árvore da base 1bc336800b4f62a03511909c466e87de80d081bf (git archive)
- medida nova: 6092831 (+2260, 0,038% sobre 5897219); total sobre 5897219: +20092 + 2260 = +22352 passos (0,379%)
- decisão do time (tech-lead, autor), abaixo de 0,5% no total, como a autorização do dono de 27/11 às 15:39 permite
  registrando cada aumento; os subprocessos (4607) seguem abaixo do teto de 4631

## SELO-EJ34-SONDA (v048 E14.418, o #1017 com a develop em 87b03dc7)

As checagens do selo do brief no `bin/forge-check` (escrita, citação e o EJ 34) passam a tirar da conta a linha de achado
e a linha de sonda conferidas com o parecer do pedido: o `bin/forge-check`, carregado pelos dois hooks do corpus, soma as
definições novas em cada carregamento. Os subprocessos não mudam.
- máquina do autor (Python 3.12, tmp a 2 níveis), `python3 -m unittest
  tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`, log sem edição:
  - a develop em 87b03dc7 (árvore por `git archive`, teto do interpretador posto em 1 só para ler a contagem):
    `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 6092831, 'ambiente': 256}`
  - o head da branch com a develop em 87b03dc7 mesclada (f5e42e6a, lógica do 38ce9041), no teto 6092831:
    `'6094490 interpretador, acima do teto de 6092831 (medida 6092831 mais o ruído 0)'`
    `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 6094490, 'ambiente': 256}`, em 556 casos
- a mesma diferença (+1659) que o review, o QA e a segurança mediram no 38ce9041 (A1 dos três pareceres em f5e42e6):
  o custo é só o da mudança; no CI, com um nível a mais do tmp, esperado 6094950 (+460), o valor que o CI mediu no
  38ce9041 (parte 4/5)
- sonda da 1ª rodada (f5e42e6) que provou o bloqueante, hoje OK com a medida nova:
  - review S1: python3 -m unittest tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks no 38ce9041 e no 87b03dc7
- medida nova: 6094490 (+1659, 0,028% sobre 5897219); total sobre 5897219: +22352 + 1659 = +24011 passos (0,407%)
- decisão do time (tech-lead, autor), abaixo de 0,5% no total, como a autorização do dono de 27/11 às 15:39 permite
  registrando cada aumento; os subprocessos (4607) seguem abaixo do teto de 4631

## HOOK-LEITURA-COM-VARIAVEL (v048 E14.511, a branch melhoria/v048-conformidade-leitura-variavel sobre a develop em ec7f8cf3)

O hook `conformidade` passa a provar, na linha crítica cuja construção não modelada é uma variável (`$X`, `${X}`), que
ela só lê (`leitura_com_variavel`): o módulo, carregado pelos dois hooks do corpus, soma as definições novas em cada
carregamento, e a prova roda nas linhas do corpus com variável e marcador crítico. Os subprocessos não mudam.
- máquina do autor (Python 3.12, tmp a 2 níveis), `python3 -m unittest
  tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`, teto do interpretador posto em 1 só
  para ler a contagem, log sem edição:
  - a develop em ec7f8cf3 (worktree destacada):
    `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 6094490, 'ambiente': 256}`
  - o head da branch sobre a develop em ec7f8cf3:
    `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 6099786, 'ambiente': 256}`, em 556 casos
- no CI, com um nível a mais do tmp, esperado 6100246 (+460)
- medida nova: 6099786 (+5296, 0,090% sobre 5897219); total sobre 5897219: +24011 + 5296 = +29307 passos (0,497%)
- decisão do time (tech-lead, autor), abaixo de 0,5% no total, como a autorização do dono de 27/11 às 15:39 permite
  registrando cada aumento; os subprocessos (4607) seguem abaixo do teto de 4631; sobram 179 passos até 0,5%

## CUSTO-HOOK-REDUZIR (v048 E14.790, a branch melhoria/v048-custo-hook-reduzir sobre a develop em f5c014d9)

DECISÃO DO DONO de 27/11 às 15h45: reduzir o custo do hook `conformidade` no corpus, sem afrouxar recusa; o 1.º corte é
o que a medida mostrar maior. Perfil por função (os mesmos passos do contador, somados por `co_qualname`) na develop:
o maior trecho do `hooks/conformidade.py` é a validação da política (`politica_valida` e as funções que ela chama),
cerca de 509 mil passos (`entrada_valida` 216495 e o gerador dela 43299, `lista_de_textos` 65656 e o gerador dela 93390,
o gerador de `politica_valida` 56317, `pacote_valido` 33960), acima de `termos_da_politica` (273095). Fora da faixa, o
maior é o `git` do `bin/forge-check` (2335417). O corte troca os geradores por `map` (o mesmo `isinstance` e as mesmas
funções, chamados de C): a decisão não muda, e os passos por item somem. Os subprocessos não mudam.
- máquina do autor (Python 3.12, tmp a 2 níveis), `python3 -m unittest
  tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`, teto do interpretador posto em 0 só
  para ler a contagem, log sem edição:
  - a develop em f5c014d9:
    `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 6099771, 'ambiente': 256}`, em 556 casos
  - o head da branch sobre a develop em f5c014d9:
    `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 5943555, 'ambiente': 256}`, em 556 casos
- no CI, com um nível a mais do tmp, esperado 5944015 (+460)
- medida nova: 5943555 (-156231 no teto, -2,56%); total sobre 5897219: +29307 - 156231 = -126924 passos (-2,152%)
- vermelho antes do verde: na develop, o mesmo teste com a medida nova falha (6099771 acima do teto de 5943555)

## ENTREGA-VOLTA-PARECER-SUPERADO (v048 E14.1029, PR 1099 volta 3, a branch melhoria/v048-entrega-pareceres-certos sobre a develop em e71f97ba)

DECISÃO DO DONO de 01/12 às 17:26 (docs/pedidos/v048.md): o aumento de custo na checagem das revisões (hook `parecer`)
está autorizado acima de 0,5%, com as duas reduções aplicadas, a medida nova com o tempo em segundos de cada execução e
aviso ao dono antes de seguir se alguma passar de 1 s. O `forge-check pr`, chamado pelo hook em cada pedido da branch,
passa a procurar o parecer reprovado escondido (apagado, fora do nome lido ou sob um parecer que não o supera) nas 4
pastas de parecer desde o merge-base. As duas reduções: (1) o `pr` faz um `rev-list` e um `git grep` só sobre as 4
pastas juntas e para ali, sem ler os briefs, se nenhuma versão cita `reprovado` e a branch; (2) por tipo, o
`reprovados_escondidos` para logo depois do `git grep` que não acha nada, sem o `rev-parse` das versões nem a leitura
da pasta no head.
- máquina do autor (Python 3.12, tmp a 2 níveis), `python3 -m unittest
  tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`, teto posto em 0 só para ler a
  contagem, log sem edição:
  - a develop em e71f97ba (cópia por `git archive`):
    `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 5939131, 'ambiente': 256}`, em 556 casos
  - o head da branch sem as reduções (7d1f2383):
    `{'execucoes': 557, 'subprocessos': 6431, 'sono': 0, 'interpretador': 6946916, 'ambiente': 256}`, em 556 casos
  - o head da branch com as reduções (duas rodadas, iguais):
    `{'execucoes': 557, 'subprocessos': 6047, 'sono': 0, 'interpretador': 6718820, 'ambiente': 256}`, em 556 casos
- as reduções tiram 384 subprocessos e 228096 passos; o que sobra vem dos casos do corpus que têm parecer reprovado
  da branch na história (o grep acha, e a leitura por tipo segue)
- no CI, com um nível a mais do tmp, esperado 6719280 (+460); o CI do head ebcb1767 (run 46743466868, suíte Python 3.12,
  parte 3/10) contou 6719472, 652 acima da medida local (6718820), não 460: 192 passos além do nível do tmp. Hipótese
  da diferença (não confirmada): o CI percorre uma história do git diferente da cópia local no `git grep` do `pr`
  sobre as 4 pastas de parecer. A medida de referência é a do CI: `MEDIDA_DO_CORPUS["interpretador"]` = 6719012 (o
  CI menos os 460 de um nível do tmp)
- DECISÃO DO TIME de 01/12 às 18:07 (docs/pedidos/v048.md): calibrar pelo CI, +192 passos (0,003%) sobre o aceito
  pelo dono, dentro da alçada do time (até +0,5%)
- medida nova: subprocessos 4631 -> 6047 (+1416); interpretador 5943555 -> 6719012 (+775457 no teto, 13,05%); total
  sobre 5897219: -126924 + 775457 = +648533 passos (11,00%)
- tempo em segundos, cronometrado por um invólucro temporário (fora do commit) no `hooks/parecer.py`, no mesmo teste do
  corpus (com o contador ligado e 4 processos em paralelo; carga da máquina de 11 em 12 núcleos), 96 execuções da
  checagem (`verificar`, que chama o `forge-check pr`) em 272 execuções do hook:

  | rodada | checagem: média | checagem: máximo | hook inteiro: média | hook inteiro: máximo | só o escondido: média | só o escondido: máximo |
  |---|---|---|---|---|---|---|
  | develop em e71f97ba | 0,207 | 0,455 | 0,096 | 0,496 | não existe | não existe |
  | branch, rodada 1 | 0,359 | 0,953 | 0,155 | 1,0003 | 0,099 | 0,296 |
  | branch, rodada 2 | 0,242 | 0,327 | 0,107 | 0,354 | 0,065 | 0,092 |
  | branch, rodada 3 | 0,258 | 0,381 | 0,114 | 0,463 | 0,071 | 0,144 |

- DECISÃO DO DONO de 01/12 às 17:56 (docs/pedidos/v048.md): avisado do pico, o dono aceitou a medida nova e mandou
  seguir: "PR 1099: seguir com a medida nova (+31% subprocessos, +13% passos; pico de 1,0003 s numa rodada sob carga
  11/12)", com a fala dele "Ok, siga." O pico de 1,0003 s foi o hook inteiro numa rodada só (a rodada 1, com a máquina
  a 11 em 12 núcleos); nas rodadas 2 e 3 o máximo ficou em 0,354 s e 0,463 s. A medida (`MEDIDA_DO_CORPUS` em 6047 e
  6718820, +1416 subprocessos e +775265 passos) não muda.

- vermelho antes do verde: o head 7d1f2383 com a medida antiga falha (6431 subprocessos acima do teto de 4631;
  6946916 passos acima de 5943555)

## LN-OBJETOS-GIT-ESCRITA (v048 E14.1199, volta 1, o #1124 sobre a develop em e0e251db)

A volta 1 fecha os caminhos de link para `.git/objects/` que a 1.ª rodada deixou livres. O `cd`/`pushd` com `$` passa
pela `pasta_do_cd`, que lê o `git rev-parse` e o opaco que cita o `.git`. O `env -C`/`--chdir` passa pela
`pasta_do_lancador`. O `rsync` passa pelo `--link-dest`. A 1.ª versão custava +1997 passos, e o CI a reprovou no run
46772656225. O corte tirou do caminho comum o que chamava função por comando:
- a regex do cp como texto, sem compilar no import
- o atalho sem lançador e sem opção de pasta
- o `cd` sem `$` direto no `caminho`
- o laço do lançador sem `Path` por palavra

Sobram +292, nos comandos que trocam de pasta com `$` e no `rsync`.
- máquina do autor (Python 3.12, tmp a 2 níveis), o mesmo teste, com a contagem lida pelo `ContadorDeTrabalho` sem
  mudar o teto:
  - a develop em e0e251db:
    `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 5939323, 'ambiente': 256}`
  - o head da branch: `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 5939615, 'ambiente': 256}`
- medida nova, depois do merge da develop (que trouxe o ENTREGA-VOLTA-PARECER-SUPERADO, teto 6719012): 6719012 + 292 =
  6719304 (+0,004%); total sobre 5897219: +648533 + 292 = +648825 passos (11,00%)
- decisão do time (tech-lead, autor), abaixo de 0,5% no total, como a autorização do dono de 27/11 às 15:39 permite
  registrando cada aumento; os subprocessos (4607) não mudam

## HISTORICO-SEM-REMOVER-SELO (v048 E14.1267, o PR 1128 sobre a develop em 41d07b80)

O hook `conformidade` confere, em cada escrita, se ela tira ou muda a linha protegida do pedido. A 1.ª versão custava
+2262 passos, e o CI a reprovou no run 46808561326 (parte 3/10: 6722026 acima de 6719764). O corte tirou do caminho comum:
- o `Counter` do Bash, trocado pela busca da regex
- o `realpath` do Write e do Edit
- a 2.ª resolução do caminho na remoção, que agora usa a do `checar_remocao`
- a conferência do alvo fora de `docs/pedidos` (o `"pedidos" in alvo.parts` antes da chamada)

Sobram +544, na checagem por alvo de escrita e no `findall` do texto do interpretador.
- máquina do autor (Python 3.12, tmp a 2 níveis), o mesmo teste, com a contagem lida pelo `ContadorDeTrabalho`:
  - o head da 1.ª versão: `{'execucoes': 557, 'subprocessos': 6047, 'sono': 0, 'interpretador': 6721566, 'ambiente': 256}`
  - o head com o corte e a develop em 41d07b80 mesclada:
    `{'execucoes': 557, 'subprocessos': 6047, 'sono': 0, 'interpretador': 6719848, 'ambiente': 256}`
- medida nova: 6719304 + 544 = 6719848 (+0,008%); total sobre 5897219: +648825 + 544 = +649369 passos (11,01%)
- decisão do time (tech-lead, autor), abaixo de 0,5% no total, como a autorização do dono de 27/11 às 15:39 permite
  registrando cada aumento; os subprocessos (6047) não mudam

## ROTULO-LISTA-DA-MAIN (v048 E14.1206, o #1123 sobre a develop em 7bdba426)

A lista da main conferida pela catraca soma +96 passos ao corpus. O custo vem do hook `parecer`, que carrega a catraca
inteira (`tests/catraca.py`), e a catraca ganhou a leitura dos rotulados da leva e a conferência da lista. Os
subprocessos (6047) não mudam.
- CI do head ebfec14c (run 46786704436, parte 3/10, tmp a 3 níveis), com a develop antes do #1124 (teto 6719012):
  `{'execucoes': 557, 'subprocessos': 6047, 'sono': 0, 'interpretador': 6719568, 'ambiente': 256}`; 6719568 - 460 =
  6719108 = 6719012 + 96
- máquina do autor (Python 3.12, tmp a 2 níveis), o head mesclado com a develop em 7bdba426 (teto 6719304, com o #1124):
  `{'execucoes': 557, 'subprocessos': 6047, 'sono': 0, 'interpretador': 6719400, 'ambiente': 256}`
- medida nova: 6719304 + 96 = 6719400 (+0,0014%); total sobre 5897219: +648825 + 96 = +648921 passos (11,00%)
- DECISÃO DO TIME de 02/12 às 01:40 (docs/pedidos/v048.md): o #1123 soma +96 passos ao corpus (0,0014%) porque o hook
  parecer carrega a catraca inteira; custo aceito na alçada do time (até +0,5%), como a autorização do dono de 27/11 às
  15:39 permite registrando cada aumento
- vermelho antes do verde: o head ebfec14c com a medida antiga falha no CI (6719568 passos acima do teto de 6719472)

### Volta 1 (E14.1274, A1 a A4 da segurança e A1 do review)

A volta soma à catraca a busca dos PRs com o rótulo, o rótulo no merge pelos eventos e o caso do `#n` de issue: +96
passos, de novo só pela carga do módulo no hook `parecer`. Os subprocessos (6047) não mudam.
- máquina do autor (Python 3.12, tmp a 2 níveis), o head fc42499f antes da volta:
  `{'execucoes': 557, 'subprocessos': 6047, 'sono': 0, 'interpretador': 6719400, 'ambiente': 256}`
- a volta sobre o mesmo head: `{'execucoes': 557, 'subprocessos': 6047, 'sono': 0, 'interpretador': 6719496, 'ambiente': 256}`
- medida nova: o teto da develop (6719304, antes do #1128) mais o custo do diff inteiro (+96 da entrega, +96 da volta)
  = 6719496 (+0,003% sobre a develop)
- com o #1128 na develop (teto 6719848, HISTORICO-SEM-REMOVER-SELO acima): 6719848 + 192 = 6720040 (+0,003%); total
  sobre 5897219: +649369 + 192 = +649561 passos (11,01%); a branch com a develop em 89858b87 mesclada mede
  `{'execucoes': 557, 'subprocessos': 6047, 'sono': 0, 'interpretador': 6720040, 'ambiente': 256}`
- decisão do time (tech-lead, autor), na alçada do time (até +0,5%), registrando o aumento como a autorização do dono
  de 27/11 às 15:39 pede

## GRUPO-B-MOVIMENTO-PROXIMO (v048 E14.1308, o #1136 sobre a develop em 351dd093)

O movimento de vários cartões e o `proximo` só do dono somam +553 passos ao corpus. O custo vem da carga do
`bin/forge-check` como módulo nos hooks (`_comum.forge_check`): as constantes novas do `proximo` (`PAINEL_DO_DONO`,
`CLASSE_DO_DONO`, `REGISTRO_DO_JARVIS`) e a função `cartoes_do_painel`. Os subprocessos (6047) não mudam.
- CI do head 23eb67ba (run 46900638687, parte 3/10, tmp a 3 níveis), com a develop em 351dd093 (teto 6720040):
  `6721053 interpretador, acima do teto de 6720500`; 6721053 - 460 = 6720593 = 6720040 + 553
- máquina do autor (Python 3.12, tmp a 2 níveis), o mesmo head:
  `{'execucoes': 557, 'subprocessos': 6047, 'sono': 0, 'interpretador': 6720593, 'ambiente': 256}`
- medida nova: 6720040 + 553 = 6720593 (+0,008%); total sobre 5897219: +649561 + 553 = +650114 passos (11,02%)
- decisão do time (tech-lead, autor), na alçada do time (até +0,5%), registrando o aumento como a autorização do dono
  de 27/11 às 15:39 pede
- vermelho antes do verde: o head 23eb67ba com a medida antiga falha no CI (6721053 passos acima do teto de 6720500)

## HOOK-LEITURA-COM-VARIAVEL (v048 E14.1371, E14.1389 e E14.1458, o PR 1142 sobre a develop em e1d3c728)

A leitura com a variável da própria linha (`nome_atribuido`, `leitura_com_variavel` e as constantes novas no hook
`conformidade`) soma +2391 passos ao corpus. Os subprocessos (6047) não mudam.
- CI do head c1b16d36 (run 46951450879, parte 3/10, tmp a 3 níveis), com a medida antiga (teto 6720040 + 460):
  `{'execucoes': 557, 'subprocessos': 6047, 'interpretador': 6722891}`; 6722891 - 460 = 6722431 = 6720040 + 2391
- máquina do autor (Python 3.12.3, tmp a 2 níveis), o head da volta 2: `{'execucoes': 557, 'subprocessos': 6047,
  'sono': 0, 'interpretador': 6722431, 'ambiente': 256}`; o mesmo head com o `hooks/conformidade.py` da develop em
  e1d3c728 cabe no teto de 6720040
- medida nova: 6720040 + 2391 = 6722431 (+0,036%); total sobre 5897219: +649561 + 2391 = +651952 passos (11,06%)
- junção com a develop em 2647062b (que já traz o GRUPO-B-MOVIMENTO-PROXIMO, +553): os custos somam. Máquina do autor
  (Python 3.12.3, tmp a 2 níveis), o merge: `{'execucoes': 557, 'subprocessos': 6047, 'sono': 0, 'interpretador':
  6722984, 'ambiente': 256}`; medida nova: 6720593 + 2391 = 6722984 (+0,036%); total sobre 5897219: +649561 + 553 +
  2391 = +652505 passos (11,06%)
- decisão do time (autor; o tech-lead confere no review da volta), na alçada do time (até +0,5%), registrando o aumento
  como a autorização do dono de 27/11 às 15:39 pede
- vermelho antes do verde: o head c1b16d36 com a medida antiga falha no CI (6722891 passos acima do teto de 6720500)

## GIT-GREP-TETO (v048 E14.1473, a leitura por blob de `versoes_que_citam` sobre a develop em 800ed5e4)
- o hook `parecer` chama o `forge-check pr`, que chama `versoes_que_citam`; a leitura por blob sempre ligada custava
  `{'subprocessos': 7007, 'interpretador': 7259720}` no corpus (+960 subprocessos, +536736 passos, acima da alçada do time);
  o corte `GREP_DIRETO_ATE = 50` deixa o corpus (levas curtas) no grep direto de antes
- máquina do autor (Python 3.12.3, tmp a 2 níveis): a develop em 800ed5e4 mede `{'execucoes': 557, 'subprocessos': 6047,
  'interpretador': 6722984}`; a branch, `{'execucoes': 557, 'subprocessos': 6047, 'sono': 0, 'interpretador': 6723944,
  'ambiente': 256}`
- medida nova: 6722984 + 960 = 6723944 (+0,014%), o carregamento do módulo com as funções novas; subprocessos iguais
- decisão do time (autor; o tech-lead revisor confere no review), na alçada do time (até +0,5%)

## AUTORIA-JSONL-TRAVA (v049 E1.7, M9.2 do G2, o PR 1161 sobre a develop em 88c4886e)
- o hook `conformidade` confere cada alvo de escrita contra o registro de autoria (`autoria_a_mao`, depois da política)
- CI (run 47208486394, parte 3/10, Python 3.12, tmp a 3 níveis): a branch mede `{'execucoes': 557, 'subprocessos': 6047,
  'sono': 0, 'interpretador': 6724618, 'ambiente': 256}`, 214 passos acima do teto de 6724404 (6723944 + 460 do nível a mais)
- medida nova: 6723944 + 214 = 6724158 (+0,003%), as chamadas da conferência nova; subprocessos iguais
- decisão do time (autor; o tech-lead revisor confere no review), na alçada do time (até +0,5%)
- volta 1 (A1 e A2 dos pareceres no d034443, A3 da segurança): o destino que recebe pasta (`registro_abaixo`), o elo com
  o registro como origem, o elo físico que já existe (`elo_do_registro`, um `stat` a mais por alvo) e o `git clean -x`
- máquina do autor (Python 3.14, tmp a 2 níveis; sem o 3.12 na máquina): o head d034443e mede `{'execucoes': 557,
  'subprocessos': 6047, 'sono': 0, 'interpretador': 6752146, 'ambiente': 256}`; o e8221bee, `{'execucoes': 557,
  'subprocessos': 6047, 'sono': 0, 'interpretador': 6753046, 'ambiente': 256}`
- medida nova: 6724158 + 900 = 6725058 (+0,013%), subprocessos iguais; o CI do PR (Python 3.12) passou no 8a0012de
- o `stat` do elo num `try` (1ff52ee4, o `PermissionError` do 3.12): `'interpretador': 6753050` na mesma máquina, +4 sobre
  o e8221bee; medida nova: 6725058 + 4 = 6725062 (+904 na volta, +0,013%)
- decisão do time (autor; o tech-lead revisor confere no review), na alçada do time (até +0,5%)
- volta 2 (A3 e A4 do review no 57f20a07): o destino que recebe pasta e o `git clean -x` conferem o registro real
  (`registro_sob`, pelo `run()`) em qualquer altura; a busca de `run/autoria.jsonl` abaixo do destino sai
- máquina do autor (Python 3.14, tmp a 2 níveis): o head 57f20a07 mede `{'execucoes': 557, 'subprocessos': 6047,
  'sono': 0, 'interpretador': 6753050, 'ambiente': 256}`; a volta, `{'execucoes': 557, 'subprocessos': 6048, 'sono': 0,
  'interpretador': 6753570, 'ambiente': 256}`
- medida nova: 6725062 + 520 = 6725582 (+0,008%) e 6047 + 1 = 6048 subprocessos (+0,017%, o `git rev-parse` da
  `copia_principal` no primeiro `run()` da execução que copia pasta)
- decisão do time (autor; o tech-lead revisor confere no review), na alçada do time (até +0,5%)

## PENDENCIAS-DO-TEXTO (v049 E1.139, G2 C4, o PR 1175 sobre a develop em 4193061f)
- o `cmd_pr` chama a `pendencias_do_texto` extraída (a mesma do caminho do status) e o `parecer_anterior` ganha o `textos`
- CI (run 47277454008, parte 3/10, Python 3.12, tmp a 3 níveis): a branch mede 6726233 passos, 191 acima do teto de
  6726042 (6725582 + 460 do nível a mais); subprocessos iguais (6048)
- medida nova: 6725582 + 191 = 6725773 (+0,003%), a chamada a mais e os argumentos da função extraída
- decisão do time (autor; o tech-lead revisor confere no review), na alçada do time (até +0,5%)

## SELAR-PREMISSAS (v049 E1.545, BRIEF-SELAR-CONFERE-PREMISSAS, o PR 1255 sobre a develop em d2dd4dd2)
- o `bin/forge-check` que os hooks carregam como módulo ganha duas regex de nível de módulo (`PR_NA_PROVA` e
  `O_QUE_A_ENTREGA_CRIA`, a volta 1 troca a `LINHA_QUE_CRIA` por ela): duas chamadas a `re.compile` por carga do módulo
- CI (run 47546810066, parte 3/10, Python 3.12, tmp a 3 níveis, head 756a3057): a branch mede 7151732 passos, 1106
  acima do teto de 7150626 (7150166 + 460 do nível a mais); subprocessos iguais (6816)
- a volta 1 mantém as duas chamadas de nível de módulo (a terceira regex não entrou; a validação da `Branch:` e a
  troca de regex só rodam no `brief selar`, fora dos hooks): a mesma diferença, +1106
- medida nova: 7150166 + 1106 = 7151272 (+0,015%), as duas regex por carga; subprocessos iguais
- decisão do time (autor; o tech-lead revisor confere no review), na alçada do time (até +0,5%)

## TRECHO-DO-DONO-CITADO (v049 E1.633, o PR 1256 sobre a develop em 41fce499)
- o trecho do dono 5d5af2b9 faz toda recusa do `conformidade` citar o trecho que a causou (`hooks/_comum.py`,
  `hooks/conformidade.py`, intocados nesta volta)
- CI (run 47579489530, parte 3/10, Python 3.12, tmp a 3 níveis, head 302086cd): a branch mede `{'execucoes': 557,
  'subprocessos': 6816, 'sono': 0, 'interpretador': 7169751, 'ambiente': 256}`, 19125 passos acima do teto de 7150626
  (7150166 + 460 do nível a mais)
- medida nova: 7150166 + 19125 = 7169291 (+0,27%), a citação montada em cada recusa; subprocessos iguais (6816)
- na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); o tech-lead revisor confere no review

## JUNÇÃO (v049 E1.648, o PR 1255 sobre a develop em 2aebb533, com o PR 1256 e o PR 1267)
- as duas origens juntas: SELAR-PREMISSAS (+1106, duas regex de nível de módulo no `bin/forge-check`) e
  TRECHO-DO-DONO-CITADO (+19125, a citação em cada recusa do `conformidade`); o PR 1267 muda o `bin/forge-check`
  fora do caminho dos hooks: a develop com ele mede o mesmo que o CI do PR 1256 (desvio -192)
- medido de novo com o comando do teste (`test_corpus_nos_dois_hooks`), Python 3.12.16, tmp a 2 níveis, 557 execuções,
  256 variáveis: develop em 2aebb533 mede 7169099 (CI 7169291), o head d0f021ee do PR 1255 mede 7151080 (CI 7151272),
  a junção mede 7170205; o desvio do 3.12.16 frente ao CI é o mesmo nos dois lados (-192)
- medida nova: 7170205 + 192 = 7170397 (+1106 sobre a develop; +20231 e +0,283% sobre 7150166), a soma exata das duas
  origens; subprocessos iguais (6816)
- na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); o CI do head da junção confere a medida

## LINK-FISICO-A-REF (v049 E1.689 e E1.849, o PR 1278 no head 46db08e0, trecho do dono)
- o trecho do dono 46db08e0 põe em `hooks/conformidade.py` o `ref_do_git` e o `fisico` na conferência da origem de
  link pelo `rev-parse` (intocado nesta volta)
- CI (run 47604602712, parte 3/10, Python 3.12, tmp a 3 níveis, head 46db08e0): mede `{'execucoes': 557,
  'subprocessos': 6816, 'sono': 0, 'interpretador': 7172483, 'ambiente': 256}`, 1626 passos acima do teto de 7170857
  (7170397 + 460 do nível a mais)
- medido de novo com o comando do teste, Python 3.12.16, tmp a 2 níveis: 7171831 no head 46db08e0 e 7171831 com as
  fixtures `gitcomum-v3-*-libera` passadas a `ln -s` (E1.849, custo igual); desvio -192 frente ao CI, o mesmo da JUNÇÃO
- medida nova: 7170397 + 1626 = 7172023 (+0,023%; +21857 e +0,306% sobre 7150166); subprocessos iguais (6816)
- na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); o tech-lead revisor confere no review

## TRAVA-PR-READY-PRAZO-3S (v049 E1.1161, PR 1362 no head 1e531364)
- o `MERGE_DE_PR.search` de `hooks/parecer.py` casa também a linha com o comando de tirar o PR do rascunho, que passa a
  ganhar o prazo longo do merge (`estender_prazo` rearma o vigia): o custo a mais vem dos casos do corpus com esse comando
- CI (run 48311802972, parte 3/10, Python 3.12, tmp a 3 níveis, head 1e531364): mede `{'execucoes': 557,
  'subprocessos': 6816, 'sono': 0, 'interpretador': 7173295, 'ambiente': 256}`, 812 passos acima do teto de 7172483
  (7172023 + 460 do nível a mais)
- medida nova: 7172023 + 812 = 7172835 (+0,011%; +22669 e +0,317% sobre 7150166); subprocessos iguais (6816)
- na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); o tech-lead revisor confere no review

## PQ-ENTREGA-COM-FORGE-CHECK-VIGENTE (v049 E1.1159 e E1.1179, PR 1364 no head d0b8b952)
- o `bin/forge-check`, que os hooks carregam como módulo, ganha a regex `MUDA_O_FORGE_CHECK` e a função
  `forge_check_da_entrega` no nível do módulo: o custo a mais é a carga delas em cada execução do corpus
- CI (run 48334088510, parte 3/10, Python 3.12, tmp a 3 níveis, head d0b8b952): mede `{'execucoes': 557,
  'subprocessos': 6816, 'sono': 0, 'interpretador': 7173848, 'ambiente': 256}`, 553 passos acima do teto de 7173295
  (7172835 + 460 do nível a mais)
- medida nova: 7172835 + 553 = 7173388 (+0,008%; +23222 e +0,325% sobre 7150166); subprocessos iguais (6816)
- na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); o tech-lead revisor confere no review

## HOOK-PRAZO-3S-CLONE-RECEM (v049 E1.1261, PR 1378)
- o `executar` de `hooks/_comum.py` mede a partida do vigia da decisão (`relogio()` e a CPU dos filhos por
  `sum(os.times()[2:4])`) para o tratador que rearma até o teto quando o `git` trabalha: 3 passos por execução armada
- CI (run 48459873461, parte 3/10, Python 3.12, tmp a 3 níveis, head 48a9d0e4, com o tratador numa função à parte):
  mede `interpretador` 7177719, 3871 passos acima do teto de 7173848 (7173388 + 460 do nível a mais), isto é, 7 passos
  (2 chamadas de função Python com o início de cada uma e 3 chamadas) em 553 execuções armadas
- com o tratador dentro do `executar` (3 chamadas: `relogio`, `os.times`, `sum`), a conta dá 553 x 3 = 1659
- medida nova: 7173388 + 1659 = 7175047 (+0,023%; +24881 e +0,348% sobre 7150166); subprocessos iguais (6816); o CI do
  head novo confere a conta (sem passo acima do teto)
- na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); o tech-lead revisor confere no review

## CATRACA-AUTORIA-CLONE (v049 E1.1645, PR 1417)
- o `Guarda.registro_sob` de `hooks/conformidade.py` confere também a pasta de controle que o `publicar` do clone lê
  (`contrib()/.forge/run`, C6 do PR-3b): uma chamada de `contrib()` (o início dela e as 3 chamadas de dentro) e o `is_dir`
- CI (head 62e8d029, parte 3/10, Python 3.12, tmp a 3 níveis): mede `interpretador` 7175518, 11 passos acima do teto de
  7175507 (7175047 + 460), com `contrib()` lido duas vezes; a volta 1 lê uma vez só: 6 passos
- medido de novo com o comando do teste, Python 3.12.16, tmp a 2 níveis: develop c47babc8 7174855, head com a base
  trazida 7174861 (+6); só o `bin/forge-check` do PR sobre a develop não muda o número (7174855); subprocessos iguais (6816)
- medida nova: 7175047 + 6 = 7175053 (+0,0001%; +24887 e +0,348% sobre 7150166)
- na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); o tech-lead revisor confere no review

## HOOK-RELEITURA-ASPA-DUPLA (v049 E1.1853, PR 1441, volta do A1 da segurança)
- a releitura do `Guarda.bash` de `hooks/conformidade.py` chama `aspas_de_fora_literais` também na palavra com `"`
  (antes, só com `'`): a aspa dupla escapada (`\"`) que sobra do `shlex` deixa de esconder o `$(…)` (sondas S1 a S4)
- CI (run 49159242212, parte 3/10, Python 3.12, tmp a 3 níveis, head 4fc60e0a): mede `interpretador` 7176727, 1214
  passos acima do teto de 7175513 (7175053 + 460 do nível a mais); subprocessos iguais (6816)
- medida nova: 7175053 + 1214 = 7176267 (+0,017%; +26101 e +0,365% sobre 7150166)
- na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); o tech-lead revisor confere no review

## DECISAO-A-MAO-RECUSADA-NA-HORA (v049 E1.2657, PR 1579)
- o Write, o Edit e o MultiEdit passam pelo `acrescenta_decisao` de `hooks/conformidade.py` (o caminho real e, no
  pedido, a decisão do dono contada pelo predicado do leitor), e o `linhas_protegidas` une as linhas de decisão
- CI (run 50159816985, parte 7/10, Python 3.12, tmp a 3 níveis, head 30a59ebd): mede `interpretador` 7177811, 1084
  passos acima do teto de 7176727 (7176267 + 460 do nível a mais); subprocessos iguais (6816), 557 execuções
- medida nova: 7176267 + 1084 = 7177351 (+0,015%; +27185 e +0,380% sobre 7150166)
- na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); o tech-lead revisor confere no review
- volta E1.2757 (ataques S1-S4 da segurança, E1.2748): a linha que o `forge_dono` conta entra na união das decisões, o
  Edit que não casa literal passa pelas aspas retas, e a escrita com a frase fora do pedido confere se um pedido a alcança
- delta do mesmo corpus no Python 3.14 local (tmp a 2 níveis): 7205240 no head 1e660985, 7207950 com a volta (+2710);
  o CI do PR confere a conta no 3.12
- medida nova: 7177351 + 2710 = 7180061 (+0,038%; +29895 e +0,418% sobre 7150166)
- na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); o tech-lead revisor confere no review

## SELO-PARALELO-SEM-QUEBRA (v049 E1.2678, PR 1581)
- o `bin/forge-check`, que os hooks carregam, ganha definições de nível de módulo: `pedido_travado` (com o decorador),
  `SeloRecusado`, `ultimo_selo`, `completar_fora`, `sem_o_historico`, o `cmd_anotar` em duas funções, duas constantes e os
  imports de `contextlib` e `io`
- CI (run 50185583704, parte 7/10, Python 3.12, tmp a 3 níveis, head d3e16c7e): mede `interpretador` 7178386, 1659
  passos acima do teto de 7176727 (7176267 + 460 do nível a mais); subprocessos iguais (6816)
- medida nova: 7176267 + 1659 = 7177926 (+0,023%; +27760 e +0,388% sobre 7150166), na base do PR
- merge da develop (E1.2963), que já traz DECISAO-A-MAO-RECUSADA-NA-HORA: 7180061 + 1659 = 7181720 (+0,023%; +31554 e
  +0,441% sobre 7150166); delta do mesmo corpus no Python 3.14 local (tmp a 2 níveis): 7207950 na develop 9808fb46,
  7209609 no merge (+1659, o mesmo do CI); o CI do PR confere a conta no 3.12
- na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); o tech-lead revisor confere no review

## HOOK-PARECER-SEM-BINARIO-DO-PLUGIN (v049 E1.3078, PR 1620)
- o `verificar` de `hooks/parecer.py`, sem o resultado gravado, monta o contorno do prazo com o `forge-check` do bin da
  raiz do plugin (`CLAUDE_PLUGIN_ROOT`, `Path`, `shlex.quote` da branch e da base); o `prazo_vencido` de `hooks/_comum.py`
  só muda no prazo vencido, que o corpus não alcança
- CI (run 50638332768, parte 4/10, Python 3.12, tmp a 3 níveis, head 50ddae4c): mede `interpretador` 7182852, 672
  passos acima do teto de 7182180 (7181720 + 460 do nível a mais); subprocessos iguais (6816), 557 execuções
- delta do mesmo corpus no Python 3.14 local (tmp a 2 níveis): 7209609 na base 465c8929, 7210281 no head (+672, o mesmo do CI)
- medida nova: 7181720 + 672 = 7182392 (+0,009%; +32226 e +0,451% sobre 7150166)
- na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); o tech-lead revisor confere no review
- volta (E1.3110, A1 da segurança e do review): o `verificar` lê o tamanho de `pedidos_da_branch` para pôr o pedido único
  no contorno; delta do mesmo corpus no Python 3.14 local (tmp a 2 níveis): 7210281 no head 39fc7d2c, 7210761 com a
  volta (+480); subprocessos iguais (6816), 557 execuções
- medida nova: 7182392 + 480 = 7182872 (+32706 e +0,457% sobre 7150166); somado ao PR 1621, que voltou ao teto de
  7181720 sem subi-lo (head 20afb4ca, -2710 passos), o total segue em +0,457%, dentro dos +0,5%; o CI do PR confere no 3.12

## CI-ITEM-ACEITA-NENHUM-NO-PARECER (v049 E1.3156, lote L1 da 0.50.5)
- o `bin/forge-check`, que os hooks carregam, ganha `conferir_documento`, `documentos_do_diff_no_estrito` e `pedido_do_slug`
  no nível do módulo; o `cmd_pr` lê `fora_do_hook` e guarda o parecer escolhido; o hook `parecer` (sem branch nem
  `pelo_status`) não lê o diff no estrito, e os subprocessos seguem iguais (6816), 557 execuções
- delta do mesmo corpus no Python 3.14 local (tmp a 2 níveis): 7210761 na base 1d6dff5b, 7211049 no head (+288)
- medida nova: 7182872 + 288 = 7183160 (+32994 e +0,461% sobre 7150166)
- na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); o tech-lead revisor confere no review; o CI do PR
  confere no 3.12

## VD3-SEM-MARCA (v049 E1.3209 e E1.3215, PR 1641)
- o `e_o_forge` e o `comparar_com_o_cache_do_projeto` do `bin/forge-check`, que o hook `parecer` carrega pelo `avaliar_versao`,
  passam a ler as cópias de `copias_de_estado` (a principal e, no clone da área de um projeto, a principal do projeto)
- CI (run 50879187793, parte 4/10, Python 3.12, tmp a 3 níveis, head 3c98a08f): mede `interpretador` 7187076, 3456 passos
  acima do teto de 7183620 (7183160 + 460 do nível a mais); subprocessos iguais (6816), 557 execuções
- volta (E1.3215): o `any` do cache no `e_o_forge` vira laço (o cache vazio, `cache_vazio`, não prova); delta do mesmo corpus no
  Python 3.14 local (tmp a 2 níveis): 7211049 na base 7c1ae84b, 7214505 no head 3c98a08f (+3456, o mesmo do CI), 7213641 com
  a volta (+2592)
- medida nova: 7183160 + 2592 = 7185752 (+35586 e +0,498% sobre 7150166)
- na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); o tech-lead revisor confere no review; o CI do PR
  confere no 3.12
