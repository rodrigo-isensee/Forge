---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fila-f5-tamanho-volta
commit: 7c0188c534b631af80f743d3e66c7b56a39ccc67
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v048 F5-TAMANHO-PELA-FERRAMENTA (brief gerar --volta), PR 1158

- ci: 7c0188c534b631af80f743d3e66c7b56a39ccc67 verde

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
