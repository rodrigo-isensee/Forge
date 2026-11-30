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

## F5-TAMANHO-PELA-FERRAMENTA (v048 E14.531 e E14.576, o #1035 com a develop em 89c8f592)

O hook `parecer`, no clone do Forge, passa a contar as linhas de código do `gh pr create` (com ou sem `--draft`) para a
`develop`: os casos do corpus com `gh pr create` no modelo do clone do Forge fazem o `git for-each-ref` dos refs, a
leitura dos filtros do primeiro `git diff` do processo e o `git diff --numstat`. A volta 1 trocou os quatro
`rev-parse --verify` da 1.ª rodada por um `for-each-ref` só (a 1.ª rodada, 6782dcb1, mediu 4723 subprocessos e 6151803
passos no CI, run 46304868439, parte 4/5).
- máquina do autor (Python 3.12, tmp a 2 níveis), `python3 -m unittest
  tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`, cada árvore num clone local, teto posto
  em 1 só para ler a contagem:
  - a develop em 89c8f592: `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 6094490, 'ambiente': 256}`
    (a medida de antes, igual)
  - o head 68393296 com a develop em 89c8f592 mesclada: `{'execucoes': 557, 'subprocessos': 4675, 'sono': 0,
    'interpretador': 6123587, 'ambiente': 256}` (os commits seguintes da volta só mudam testes e esta prova)
- diferença: +68 subprocessos e +29097 passos. Com `env -i` (tmp a 4 níveis) as duas árvores dão outros números
  (4609 e 4677; 6103534 e 6132411), mas a mesma ordem de diferença (+68 e +28877): o teto vale do ambiente acima, que
  reproduz a medida de antes
- medida nova: subprocessos 4675 (o medido; o teto de antes, 4631, tinha folga de 24) e interpretador 6123587 (+29097,
  0,493% sobre 5897219); total sobre 5897219: +24011 + 29097 = +53108 passos (0,901%)
- com a develop em b8a052cd mesclada (E14.584, depois do HOOK-LEITURA-COM-VARIAVEL), mesma máquina e mesmo teste: a
  develop dá `{'execucoes': 557, 'subprocessos': 4607, 'sono': 0, 'interpretador': 6099771, 'ambiente': 256}` e a
  árvore mesclada `{'execucoes': 557, 'subprocessos': 4675, 'sono': 0, 'interpretador': 6128868, 'ambiente': 256}`: a
  mesma diferença (+68 e +29097); medida nova sobre a de antes (6099786): interpretador 6128883; total sobre 5897219:
  +29307 + 29097 = +58404 passos (0,990%)
- pergunta ao dono de 29/11 23:59 (autorizar o teto novo, +0,9%); DECISÃO DO DONO de 30/11 06:56: "não aceito os
  0,9%. O meu limite é 0,5%. O autor faz a trava sair na hora em qualquer comando que não seja gh pr create, e só
  nesse caso faz o trabalho todo; meça de novo. Se mesmo assim não couber, me traga o número."
- medida de novo, por caso (E14.584, volta 2): cada caso do corpus rodado sozinho com o contador, na develop em
  b8a052cd e no head 4a9bbf09 mesclado a ela, mesma máquina: 556 casos; 536 dão a mesma contagem nas duas árvores (a
  trava já sai na hora fora do `gh pr create`: o F5 só roda dentro do `pull_request`, que só o create alcança); os
  +29097 passos e +68 subprocessos estão todos nos 20 casos com `gh pr create` (1214 ou 1215 passos e 3 subprocessos
  por create; 2418 e 5 nos quatro FD15a/b/g/h). A guarda do HEAD solto (A7 do review) não acrescenta chamada nem laço
- número para o dono: F5 sozinho +29097 passos (0,493% sobre 5897219); total acumulado +58404 (0,990%). Acima do
  limite de 0,5% no total: o item não entra na develop sem nova decisão do dono
