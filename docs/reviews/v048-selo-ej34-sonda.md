---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-selo-ej34-sonda
commit: 38ce9041c61d448383ff2f196b1aa7517a348754
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048, família do selo: texto citado dos pareceres conferidos fora do EJ 34, da escrita e da citação (PR #1017), 1ª rodada

E14.414 (tech-lead): [branch melhoria/v048-selo-ej34-sonda] review do PR PR 1017, 1ª rodada no head 38ce9041 (E14.414).

## Verificação
- Diff lido: 87b03dc7..38ce9041 (merge-base com a develop), 8 arquivos; código só em bin/forge-check (cerca de 32 linhas, dentro do H1) e na lista de bin/forge-testes; o resto é teste, spec de mutante e fragmento de changelog.
- Um comportamento: a mesma exceção (linha de achado e de sonda copiada de parecer conferido do pedido, só com `Volta-de:` e `--ref`, só se o texto bate) chega às três checagens: escrita (`sem_texto_de_achado` com a decisão ` · <decisão>` mantida), EJ 34 (`travas_dos_evals` recebe `sondas`) e citação (`sem_citacao_conferida` em `citacoes_da_p2`). A decisão do Jarvis no fim da linha segue lida: o `rpartition(" · ")` só tira o texto que bate com o parecer, e caminho ou sha posto na decisão continua cobrado (teste "decisão").
- Nenhum caminho fora das linhas citadas escapa: texto, espera, id e separador alterados, caminho ou sha numa linha nova, sem `--ref`, sem `Volta-de:` e parecer de outro pedido seguem recusados (tests/test_brief_ej34_sonda.py). As tuplas de 4 campos de `esperas_do_pedido` não colidem com as de 3 lidas pela escrita e pelo EJ 34.
- Testes com o texto literal dos pareceres do #1003 (A1, A2), do #1011 (S1, A1) e do #1015 (A1, S1): `python3 -m unittest tests.test_brief_ej34_sonda tests.test_brief_sonda_escrita`, 25 testes, OK.
- Mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v048-selo-ej34-sonda.json tests/mutantes/v048-selo-ej34-sonda-2.json`: M1 a M15 morreram, um por guarda mudada (`--cobertura --base 87b03dc7` lista as linhas 5087, 9323, 9324 e 9333 cobertas). Specs editadas: M12 de v0481-brief-sonda-escrita-2 morreu; I70 de v0433-integracao-5 relida (só o `de` acompanha a linha 9755).
- CI do head vermelho: `gh pr checks 1017`, run 46275576934 no 38ce9041, `suíte (python 3.12, parte 4/5)` falha em `test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks` (anotação do check: interpretador acima do teto). Reproduzido no head e passa na base (S1): é do diff, não infraestrutura; sem rerun (`R-CUSTO`).
- bin/forge-check é protegido: rótulo do time depois das revisões; o PR segue em rascunho e sem rótulo.

## Achados
- A1 (bloqueante) tests/apoio_volta_unica.py:240 · CI parte 4/5 vermelha: o corpus dos hooks (que carregam bin/forge-check) conta 6094950 passos no CI e 6094490 local, acima do teto 6092831 com ruído 0; na base passa. Remedir MEDIDA_DO_CORPUS com a linha de histórico e a prova em tests/provas/v0479-corpus-custo.md, como no #1009.
- A2 (recomendado) bin/forge-check:9755 · na escrita e no EJ 34 a sonda conferida perde só a entrada; a espera segue lida, enquanto na citação sai inteira (com a espera conferida). Caminho de worktree na espera de sonda do parecer ainda recusaria: alinhar com `sem_citacao_conferida` ou registrar o porquê.

## Sondas
- S1 · python3 -m unittest tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks no 38ce9041 e no 87b03dc7 · espera: OK nos dois · obtido: 38ce9041 FAILED (interpretador 6094490, teto 6092831), 87b03dc7 OK

## Parecer
Reprovado. A lógica faz o que a decisão do dono pede, nas três checagens, sem escape fora das linhas citadas, e os 15 mutantes morrem. O bloqueio é o A1: o diff sobe a contagem de passos do corpus dos hooks acima da medida, e a parte 4/5 do CI do head fica vermelha de forma determinística (passa na base). Correção do autor: remedir a medida com prova, sem mexer na lógica; na volta, leio só o delta. O A2 vira cartão depois do merge.
