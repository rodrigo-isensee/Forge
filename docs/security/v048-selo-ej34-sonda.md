---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-selo-ej34-sonda
commit: 38ce9041c61d448383ff2f196b1aa7517a348754
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1017, família do selo, E14.416)

1ª rodada no head 38ce9041, diff desde a base 87b03dc7 (`bin/forge-check`, `bin/forge-testes`, `tests/test_brief_ej34_sonda.py`, mutantes, fragmento do changelog). Decisão do dono por referência: E14.410 e E14.377 do pedido v048.

CI do head 38ce9041 (run 46275576934): vermelho na suíte, parte 4/5 (A1). No mérito de segurança, o controle não tem achado.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`, conferência do `brief selar`: barreira de escrita, EJ 34, citação de sha).

## Achados
- A1 (bloqueante) tests/test_hooks_volta_corpus.py:228 · CI do head vermelho: test_corpus_nos_dois_hooks dá interpretador 6094950 acima do teto 6093291 (ruído 0, contagem determinística); o código novo do bin/forge-check, carregado no corpus dos hooks, passou da medida. Reduzir o custo ou remedir MEDIDA_DO_CORPUS com prova em tests/provas.

## O que foi conferido
Pergunta do brief: fora do texto que bate com o parecer conferido do próprio pedido, nada escapa das três checagens.

- Porta única: as três isenções leem só o conjunto de `sondas_conferidas` (`bin/forge-check:5074`), vazio sem `Volta-de:`, sem `--ref`, com erro de leitura, com parecer de outro pedido ou com problema (`sondas_do_pedido`, `achados_do_pedido` e `esperas_do_pedido`, este em `bin/forge-check:5084`, filtram `pedido` e `problemas`). Testes: `test_sem_ref_ou_sem_volta_de_segue_recusado`, `test_sha_fora_da_linha_ou_sem_ref_segue_conferido`, `test_sonda_de_parecer_de_outro_pedido_segue_conferida`.
- Igualdade exata: achado por (tipo, id, texto com `[arquivo:linha]`); sonda por (tipo, id, entrada) no EJ 34 e na escrita, e por (tipo, id, entrada, espera) na citação de sha (`bin/forge-check:9329`). Ids `A<n>` e `S<n>` não colidem entre os dois formatos de linha.
- Recomendado decidido (`bin/forge-check:9318`): só sai o texto conferido antes do último ` · `; a decisão fica na linha e segue nas três checagens. Separador a mais, texto alterado ou decisão com caminho, sha ou worktree: a linha inteira segue conferida.
- A marca `(<tipo> <sha7> <id>)` nunca sai: o sha7 dela segue na citação (`SHA_CITADO`, 7 a 40 hex, `bin/forge-check:9560`).
- EJ 34 (`bin/forge-check:9755`) e citação (`bin/forge-check:9649`) aplicam a mesma remoção; o `espera:` da sonda segue no EJ 34 e na escrita.

Sondas próprias, nas funções do head (todas falham fechado): decisão do recomendado com sha estranho e com worktree de outra branch seguem na linha; sonda com sufixo depois do `espera:` igual segue inteira na citação; dois separadores ` · ` mantêm o texto; tipo trocado (`review` no lugar de `revisao-seguranca`) mantém o texto; `\r` no fim da sonda mantém a linha inteira na citação. Rodados localmente `tests.test_brief_ej34_sonda` e `tests.test_brief_sonda_escrita`: 25 testes, OK.

Confiança herdada (fora deste delta, já aceita no BRIEF-SONDA-ESCRITA): o texto isento é o do parecer na `--ref`, gravado pelo papel dono da pasta (hook `conformidade`); este PR não amplia quem escreve o parecer, só as checagens que o leem.

## Detalhe dos achados
A1. Evidência: job 141386031118 (suíte, parte 4/5) do run 46275576934 no head; `tests/test_hooks_volta_corpus.py:228`; `MEDIDA_DO_CORPUS` em `tests/apoio_volta_unica.py:239`. A develop na base 87b03dc7 não tem o código novo. Caminho: o teto do corpus é o controle de custo dos hooks (CORPUS-CUSTO-CONTADOR); entrar com ele vermelho tira a catraca de custo da próxima mudança, e o CI do Revisar-sha não fica verde para o merge. Severidade: baixa no mérito, bloqueante como portão. Correção mínima: cortar o trabalho a mais no caminho que os hooks carregam, ou remedir a medida no CI com a prova registrada em `tests/provas/`, como em `tests/provas/v0479-corpus-custo.md`. Esforço P. Dono: tech-lead (autor do PR).

No mérito de segurança (o que o brief pede), nada escapa. A superfície tem severidade baixa: o que deixa de ser conferido é texto idêntico ao de um parecer válido do mesmo pedido. Com o A1 corrigido e o CI verde, a volta por delta pode aprovar.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, sondas locais só com a biblioteca padrão, os dois módulos de teste acima e o log do CI do head; a suíte inteira fica no CI.
