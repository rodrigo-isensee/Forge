---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-hook-prazo
commit: bd6751e565123e95c8003b7f9a201348e1dac19c
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 hook-prazo (E1.206, PR 1182)

O código e os testes estão corretos: vermelho antes do verde provado, M1 a M9 mortos. O que reprova é a conferência de texto do PR no CI (R-CONTRIB), que não é verde no head.

## Achados
- A1 (bloqueante) docs/pedidos/v049.md:1 · "catraca (conferência)" falha no head bd6751e5: o corpo do PR 1182 não tem as seções "Projeto de origem" e "Como medir" (R-CONTRIB; traz "Como testar"). Corrigir o corpo do PR; o check reroda sem novo push.

## Critério → teste → resultado
Sem especificação UX (correção de controle); os critérios são os 4 ataques do corpo do PR e as regras HOOK-PRAZO-SOB-CARGA e VIGIA-PRAZO-TRAVA.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ataque 1: carga forjada pelo ambiente | CalculoDoPrazo.test_ataque_carga_forjada_pelo_ambiente_nao_alonga; M3 | teto, ambiente | passou |
| Ataque 2: leitura falha ou valor inválido | test_ataque_leitura_que_falha_ou_valor_invalido_fica_no_prazo_comum; M1, M2 | NaN, inf, negativo | passou |
| Ataque 2: leitura demora, recusa no prazo comum | PrazoSobCargaNoVigia.test_ataque_leitura_da_carga_que_demora_recusa_no_prazo_comum; M6 | vencido recusa | passou |
| Ataque 3: sem getloadavg, sem afinidade, cpu_count None | test_ataque_windows_sem_a_leitura_da_carga_nem_a_afinidade; M7, M8 | 1 núcleo | passou |
| Ataque 4: teto cabe no timeout do hooks.json | test_ataque_teto_cabe_no_timeout_do_hooks_json_com_folga; M3 | teto 7,5 s + 2x0,5 s | passou |
| Cresce com a carga, nunca encurta | test_cresce_com_a_carga_por_nucleo_ate_o_teto, test_nunca_encurta_nem_o_prazo_largo_dos_testes, test_merge_sob_carga_nao_encurta; M4, M5 | carga menor que 1, prazo 120 | passou |
| Libera o que cabe, recusa o vencido; idade do processo | test_carga_alta_libera_o_que_cabe_e_recusa_o_vencido, test_carga_conta_da_partida_do_processo | fronteira do prazo | passou |
| CORPUS-CUSTO-CONTADOR: não lê a carga no teto | test_prazo_no_teto_do_merge_nao_le_a_carga; M9 | prazo igual ao teto, logo abaixo | passou |
| Lançador dos fixtures | LancadorDosTestes.test_producao_fixa_a_carga_e_producao_carga_usa_a_real | n/a | passou (passa na base; só confere o lançador de teste) |

## Vermelho antes do verde
Comando: bin/forge-testes --vermelho b4403ea83d1c820c71f59d0c14a22c423992dd45 --modulos test_pr_hook_prazo

```
vermelho: base=b4403ea83d1c head=bd6751e56512 módulos=test_pr_hook_prazo (restrito por --modulos)
revertidos à base: changelog.d/v049-hook-prazo.md, hooks/_comum.py
contagem: não prova (passa na base)=19; prova (API ausente)=11
```

Os 11 testes novos de prazo (6 de CalculoDoPrazo, 5 de PrazoSobCargaNoVigia) dão H=ok e B=erro; nenhum cai no HEAD. Os 19 "não prova" são herdados (GravacaoDoForgeCheck, PrHookPrazo) mais LancadorDosTestes, que só confere o lançador de teste.

## Mutantes
Carga 0,9 (abaixo de 8) antes de rodar. Comando: bin/forge-mutante tests/mutantes/v049-hook-prazo.json tests/mutantes/v049-hook-prazo-2.json, rc=0.

```
M1 · morreu · hooks/_comum.py:2857 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M2 · morreu · hooks/_comum.py:2859
M3 · morreu · hooks/_comum.py:2865
M4 · morreu · hooks/_comum.py:2865
M5 · morreu · hooks/_comum.py:2872
M6 · morreu · hooks/_comum.py:3014
M7 · morreu · hooks/_comum.py:2855
M8 · morreu · hooks/_comum.py:2856 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M9 · morreu · hooks/_comum.py:3014
```

A checagem de cobertura (--cobertura --base b4403ea8) mostra toda condição mudada coberta por mutante declarado (M1 a M9), nenhuma sem mutante. Nenhum sobrevivente.

## Testes de hooks que caíam por tempo
python3 -m unittest tests.test_hooks.SondaS1ComRelogioFalso tests.test_hooks_volta_propriedades.VigiaAgentesPesado: 12 testes, OK. A suíte inteira não rodou aqui (ordem do dono); vale o CI.

## CI
- ci: bd6751e565123e95c8003b7f9a201348e1dac19c NÃO verde: o check "catraca (conferência)" falha (A1). Os demais checks do head passam (suíte 1/10 a 10/10, bateria de pareceres, passos, verificações longas, python 3.14, instalação, teto de pulados, árvore já provada). O check "catraca" também espera o rótulo do dono (hooks/_comum.py é controle).

## Provas
- PQ-3: gh pr checks 1182 não dá rc=0: "catraca (conferência)" fail (R-CONTRIB, corpo do PR).
