---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fila-f5-tamanho-volta
commit: a5c51eb864dfbd6f2cd5854a9972f7e04f23b790
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v048 F5-TAMANHO-PELA-FERRAMENTA (brief gerar --volta), PR 1158

- ci: a5c51eb864dfbd6f2cd5854a9972f7e04f23b790 verde

`gh pr checks 1158` no head: todos os checks concluídos passam (suíte 1 a 10/10, python 3.14, instalação, verificações longas, teto de pulados, passos, pareceres, conferência da catraca); pendentes só "bateria (espera parecer)" e "catraca (espera rótulo)", que esperam parecer e rótulo.

## Critério, teste, resultado
| Critério (comportamento do item) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Acima do teto, a volta avisa no stderr com o corte sugerido e segue gerada | test_item_acima_do_teto_avisa_na_volta_com_o_corte (200 linhas, teto 150) | logo acima do teto | passa; vermelho na base (falha de asserção) |
| No teto, não avisa | test_item_dentro_do_teto_nao_avisa (150 linhas) | exatamente o teto | passa; passa também na base (teste negativo), coberto pelo mutante F5V-M2 |
| Git que não lê o diff: aviso de não conferido, sem derrubar o gerador | test_diff_que_o_git_nao_le_avisa_nao_conferido (Base-sha com 40 zeros) | base não resolvida | passa; vermelho na base (API ausente) |

## Provas
- vermelho (bin/forge-testes --vermelho 8adc3059d9b5 --modulos test_f5_tamanho_na_volta, rc=0): prova (asserção)=1; prova (API ausente)=1; não prova (passa na base)=1.
- mutantes (bin/forge-mutante tests/mutantes/v048-fila-f5-tamanho-volta.json, carga 5,05): F5V-M1 morreu (erro, controle verde), F5V-M2 morreu, F5V-M3 morreu, F5V-M4 morreu; nenhum sobrevivente.
- forge-mutante --cobertura --base 8adc3059: nenhuma linha de guarda de tamanho_na_volta nem do laço em gerar_volta sem mutante; as linhas de trabalho_da_branch e desde_valido são de outros cartões da pilha (spec v048-fila-forge-check.json).
- A suíte inteira não foi rodada à mão (ordem do dono); vale o CI do head.

## Observações
- O aviso só avisa e não para a geração, conforme o docstring e o teste; quem barra é a abertura do PR e o pr-texto.
- A pilha traz também o git em lote, o ruído de VOLTAS-REVISOR-WT e specs de mutantes editadas de outros cartões; fora do escopo desta etapa, cobertos por seus próprios pareceres.

## Revalidação no head a5c51eb8 (E14.1556, só o delta do merge da base)
- Delta: `git diff 629e298e a5c51eb8` em `bin/forge-testes` é uma linha, a tupla `FORGE_CHECK`, que mantém `test_voltas_revisor_wt_ruido` (do PR 1156, já na develop) e `test_f5_tamanho_na_volta` (deste PR); os dois módulos existem em `tests/`. A tupla tem 191 nomes na base e 192 no head (+1), com as mesmas duplicatas já herdadas da base (163 e 164 únicos); nenhuma regressão da união. O resto do merge veio da base e fica fora do domínio.
- Os 3 testes e os 4 mutantes da 1.ª rodada não mudaram (`bin/forge-check` e `tests/test_f5_tamanho_na_volta.py` iguais); valem o vermelho e os mutantes acima. Mutante não rerrodado: o delta não toca o código dele, e a carga da máquina estava em 9,88 (acima de 8).
- Check-runs do commit a5c51eb8 (API do GitHub): suíte 1 a 10/10, bateria (pareceres, passos, python 3.14, verificações longas), instalação, teto de pulados, catraca (conferência) e árvore já provada na develop, todos `success`; o head atual do PR (ecc47444) só soma o parecer do review.
