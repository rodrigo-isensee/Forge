---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-h10-partes-em-comum
commit: 94ba926cc9e55a4f26ff044a41c30bc09fed30a0
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v049 (E1.1545, PR 1401, partes_com_arquivo_em_comum do H10)

Etapa E1.1550. Diff contra o Base-sha 34899e71: `bin/forge_tamanho.py` (+34), `tests/test_forge_tamanho.py` (+45), `tests/mutantes/v049-h10-partes-em-comum.json` (M1 a M6), fragmento em `changelog.d/`. Um comportamento só, função sem chamador, dentro do teto H1.

## Achados
- A1 (bloqueante) bin/forge_tamanho.py:206 · `./` (a raiz, uma pasta) escapa da recusa de pasta/: o `removeprefix("./")` roda depois do filtro e deixa o item vazio, que não termina em `/`; a parte passa sem erro, contra a falha fechada da docstring (S1), e duas partes `./` dão erro de nome vazio (S2). Trate `./` como pasta e teste-o.

## Sondas
- S1 · partes_com_arquivo_em_comum({P1..P4: "bin/p<k>.py", "P5": "./"}) · espera: erro "partes: P5: ./ é glob ou pasta" · obtido: ([], [])
- S2 · partes_com_arquivo_em_comum({P1..P4: "bin/p<k>.py", "P5": "./", "P6": "./"}) · espera: erro de pasta em P5 e P6 · obtido: (['partes: P5 <-> P6: '], [])

## Verificações
- ci: 94ba926cc9e55a4f26ff044a41c30bc09fed30a0 verde (`gh pr checks 1401`: suíte 1/10 a 10/10, instalação, verificações longas, passos, teto de pulados, árvore já provada e `catraca (conferência)` verdes; `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam o parecer e o rótulo do dono).
- catraca: o run 48765909996 (10:40) caiu com a conferência em failure (descrição sem as seções); o run 48766094090 (10:41), da descrição completada, deu `catraca (conferência)` verde e fica em `catraca (espera rótulo)`: falta só o rótulo do dono, que este parecer não aplica.
- mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v049-h10-partes-em-comum.json` em 94ba926c: M1 a M6 morreram (bin/forge_tamanho.py:206, 216, 218, 225, 227, 218). A rodada que o autor não fez por carga.
- cobertura: `bin/forge-mutante --cobertura --base 34899e71ef38d5b4441dad8fea5d3564e29feb58`: as 5 condições do diff cobertas (206, 216, 218, 225, 227).
- suíte inteira não rerrodada (G3); o CI do head basta.

## Parecer
Reprovado por A1. O resto está correto e legível: a comparação par a par ordenada dá saída determinística, os nomes passam por `sem_controle`, o aviso de 4 a 6 partes só avisa, e cada guarda tem teste do ramo de falha com mutante que morre. A correção é de uma linha em `itens_da_linha` (bin/forge_tamanho.py:206): tratar `./` como pasta (só mover o `removeprefix` para antes do filtro descartaria `./` em silêncio quando a parte tem outro arquivo); com teste de `./` em `test_glob_ou_pasta_recusa_sem_comparar` e o M1 ajustado ao novo trecho. Na volta, só o delta (`forge-check parecer delta`).
