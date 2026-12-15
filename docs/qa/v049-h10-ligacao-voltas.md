---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-h10-ligacao-voltas
commit: 133d6b3ba7d71cbf0e100539b2db8d7bedb2904d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 H10, ligação da entrega às voltas (PR 1497, E1.2296)

- ci: 133d6b3ba7d71cbf0e100539b2db8d7bedb2904d verde
`gh pr checks 1497` no head `fcc94c31` (que só soma `docs/security/` ao `133d6b3b`) e `check-runs` do `133d6b3b`: suíte 1 a 10 de 10, instalação, teto de pulados, `bateria (passos/pareceres/python 3.14/verificações longas/suíte verde)`, mutação das duas specs do diff, `árvore já provada` e catraca (conferência): todos verdes; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam este parecer e o rótulo.

## Escopo testado
Diff `80ee33d4...133d6b3b`: linha `voltas: <MAE> entrega:` no `voltas --tempo` (`bin/forge_voltas.py`: `linha_da_entrega`, `_forma`, `_escapada`), o `ctx` real (`bin/forge-check:7604`), o mapa de `bin/forge-testes` e os testes `test_voltas_entrega` (+2) e `test_voltas_entrega_ligacao` (novo, 6). Total: 8 testes novos.

## Critério → teste → resultado
| Obrigação (E1.2242) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| (b) `--tempo` imprime a linha com os campos de `horas_da_entrega`, pelo ctx real | test_1_tempo_liga_a_linha_da_entrega_com_o_ctx_real | ctx real, não o falso | passou; vermelho na base |
| (b) sem `--tempo` nada muda | test_1_sem_tempo_nada_novo | com e sem `--pedido` | passou (negativo, passa na base por desenho) |
| (b) pedido sem parte não ganha linha | test_4_pedido_sem_parte_nao_ganha_linha | `-EXTRA`, `ENTX-P1`, `-PX` | passou (negativo) |
| (b) duas mães, uma linha cada, parte aberta não vira 0 | test_5_duas_maes_uma_linha_cada_em_ordem_e_a_aberta_nao_vira_zero | ordem, `parte-aberta` | passou; vermelho na base |
| (c) forma não ASCII derruba e sai escapada em ASCII | test_2_forma_nao_ascii_derruba_e_sai_escapada_sem_controle; test_formas_nao_ascii_com_cara_de_parte_derrubam_todos_os_campos | dígito árabe, largura zero, hífen Unicode, largura plena, NBSP, quebra de linha, espaço, sinal de menos | passou; vermelho na base |
| (c) uma linha de entrega por mãe | test_3_uma_linha_de_entrega_por_mae | forma estranha não duplica a linha | passou; vermelho na base |
| (c) sem cara de parte, nem normalizada, não derruba | test_sem_cara_de_parte_nem_normalizada_nao_derruba | `-extra`, `entx-p1`, `-px`, X de largura plena, homóglifo cirílico (limite declarado) | passou (negativo) |

## Vermelho antes do verde
`bin/forge-testes --vermelho 80ee33d49eb441bb681aad2eea2014928dc09a3c --modulos test_voltas_entrega,test_voltas_entrega_ligacao`, rc=0:
```
vermelho: base=80ee33d49eb4 head=fcc94c318d18 módulos=test_voltas_entrega,test_voltas_entrega_ligacao (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, bin/forge_voltas.py, changelog.d/..., docs/security/...
test_formas_nao_ascii_com_cara_de_parte_derrubam_todos_os_campos · H=ok · B=falha · prova (asserção)
test_1_tempo_liga_a_linha_da_entrega_com_o_ctx_real · H=ok · B=falha · prova (asserção)
test_2_forma_nao_ascii_derruba_e_sai_escapada_sem_controle · H=ok · B=falha · prova (asserção)
test_3_uma_linha_de_entrega_por_mae · H=ok · B=falha · prova (asserção)
test_5_duas_maes_uma_linha_cada_em_ordem_e_a_aberta_nao_vira_zero · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=18; prova (asserção)=5
```
Dos 8 testes novos, 5 caem na base por asserção de valor. Os 3 que passam na base (`test_1_sem_tempo_nada_novo`, `test_4_pedido_sem_parte_nao_ganha_linha`, `test_sem_cara_de_parte_nem_normalizada_nao_derruba`) são negativos: guardam que a mudança não dispara onde não deve, e a prova deles é a mutação (M10 a M12). Os 18 restantes são anteriores. À mão, `unittest tests.test_voltas_entrega tests.test_voltas_entrega_ligacao tests.test_voltas`: 71 testes, OK (1 pulado, anterior).

## Mutantes
`bin/forge-mutante --processos 2 tests/mutantes/v049-h10-ligacao-voltas.json tests/mutantes/v049-h10-ligacao-voltas-2.json`, rc=0, `rev=fcc94c318d18`: M1 a M13 todos `morreu` (linhas 171, 172, 177, 195, 196, 225, 229 e 372 de `bin/forge_voltas.py`, e 7604 de `bin/forge-check`), nenhum sobrevivente.
```
base=80ee33d49eb441bb681aad2eea2014928dc09a3c mb=80ee33d49eb441bb681aad2eea2014928dc09a3c rev=fcc94c318d1897e6d2171ff278bd8cc73c439907
```
Lista contra o diff, `bin/forge-mutante --cobertura --base 80ee33d4`: as linhas 171, 172, 177, 195, 196, 225, 229 e 372 de `bin/forge_voltas.py` constam como cobertas; nenhuma condição Python mudada sem mutante (a 7604 é entrada de dicionário de contexto, sem guarda, com o M13 declarado).

## Mapa em bin/forge-testes
`test_voltas_entrega_ligacao` está na tupla `FORGE_CHECK` (1 ocorrência), e `forge-testes --afetados --base 80ee33d4 --listar` o lista: o módulo novo roda quando `bin/forge-check` ou `bin/forge_voltas.py` mudam.

## Bordas e limites
Sem E2E de navegador nem acessibilidade (CLI). Limite aceito e documentado no changelog: homóglifo de outro alfabeto (cirílico) não é detectável; o teste negativo o fixa. Nenhum teste em `skip` por mim. Sem teste de velocidade neste pedido; os mutantes rodaram com load1/nproc 0.00.
