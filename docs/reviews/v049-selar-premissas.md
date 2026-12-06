---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissas
commit: 9ab70e653b8916513472e000c6d7eef5888e71e3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1255, BRIEF-SELAR-CONFERE-PREMISSAS, revalidação E1.667)

Escopo: revalidação só do delta da junção da develop, `80edd027..9ab70e65` (delta lido: `forge-check parecer delta docs/reviews/v049-selar-premissas.md`, no domínio `bin/forge-check`, `tests/apoio_volta_unica.py`, `tests/provas/v0479-corpus-custo.md`; o resto do intervalo são os pareceres da rodada E1.634 a E1.636 e os merges d0f021ee e 9ab70e65 da develop). Rodada anterior (E1.634) no head 80edd027.

- ci: 9ab70e653b8916513472e000c6d7eef5888e71e3 verde
- CI do head (run 47587504986, headSha 9ab70e65): suíte partes 1/10 a 10/10 (a 3/10, do corpus, verde com a medida nova), passos, python 3.14, verificações longas, instalação, teto de pulados e árvore provada verdes; catraca (run 47587504903) conferência verde; `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, esperam este parecer e o rótulo do dono, que não reprova.
- patch da branch igual antes e depois da junção (linhas +/- de `git diff d2dd4dd2 80edd027` contra `git diff 2aebb533 9ab70e65`, por arquivo): `bin/forge-check`, `tests/test_selo_e_entrega.py`, os dois specs de mutante, `tests/mutantes/acelera-p2-parte3.json` e o fragmento iguais; só `tests/apoio_volta_unica.py` e `tests/provas/v0479-corpus-custo.md` mudam. Os trechos de `bin/forge-check` no delta (`so_pareceres_depois`, `revisar_vale_como_desde`, `parecer_sobre_o_codigo`) vêm da develop (PR 1267) e estão em 2aebb533.
- teste afetado rodado aqui: `python3 -m unittest tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks` OK (46,7 s, Python 3.14 local; a medida do interpretador é a do 3.12, que a parte 3/10 do CI confere). Nenhum mutante rodado (a mutação é do CI).

## Achados
- A4 (recomendado) docs/pedidos/v049.md:270 · o corte H1 (desenho existente e pergunta aberta) diz "ficam para ideia", mas não há ideia registrada no quadro; traga as duas como ideias depois do merge.
- A5 (recomendado) bin/forge-check:10355 · a janela de até 6 palavras depois do verbo ainda dispensa caminho que não é criado: "- abra o PR e confira bin/apps" sai sem bin/apps (sonda local). Falso negativo só (nunca reprova à toa); restringir `abr[ae]` ao objeto com caminho ou encurtar a janela.

## Sondas

## Parecer
Aprovado. Revalidação E1.667, delta da junção:

- `MEDIDA_DO_CORPUS["interpretador"]` vai de 7169291 (develop, TRECHO-DO-DONO-CITADO) a 7170397 = 7169291 + 1106 (SELAR-PREMISSAS), a soma exata das duas origens; +20231 sobre 7150166 = +0,283%, dentro da alçada de +0,5% dos hooks e abaixo do teto autorizado de 7176400; subprocessos iguais (6816). O comentário mantém o bloco da develop e resume o da branch, com a prova "JUNÇÃO" nova em `tests/provas/v0479-corpus-custo.md`, cujas contas batem (7170205 + 192 = 7170397; desvio -192 igual nos dois lados). A parte 3/10 do head confirma.
- `bin/forge-check` juntou sem conflito e o patch da branch nele não mudou. Sem defeito novo no delta.
- Achados: A1 a A3 seguem fechados (rodada E1.634); A4 e A5 (recomendados) seguem abertos, como cartão depois do merge; a âncora de A5 passa a 10355 pelas linhas que a develop somou acima. O rótulo `afrouxa-regra` é do dono e não reprova.

Rodada E1.634 (80edd027): A1 fechado com a medida 7151272 e a prova "SELAR-PREMISSAS"; A2 fechado com `O_QUE_A_ENTREGA_CRIA` e `test_palavra_de_criar_so_dispensa_o_caminho_que_a_segue`; A3 fechado com SP-M9 e SP-M10; volta 1 (`branch_de_trabalho_valida` antes do `gh`, `PR_NA_PROVA` depois das opções e na URL) e volta 2 (SP-M11 a SP-M14, um por guarda nova) sem defeito; código abaixo do teto H1.
