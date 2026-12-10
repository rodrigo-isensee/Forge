---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-espera-rotulo-para
commit: 284961505d2316a67eed420ee7c49b02d69ee057
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 FECHAR-ESPERA-ROTULO-PARA (E1.677, PR 1273)

- ci: 284961505d2316a67eed420ee7c49b02d69ee057 verde

`gh pr checks 1273` no head: tudo verde (suíte 10/10 em python 3.12, instalação, teto de pulados, catraca, catraca (conferência)); só `bateria (espera parecer)` pendente, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| ESPERA-ROTULO-PARA: `--esperar-rotulo` com a catraca parada no rótulo sai 6, `esperando rótulo <head>`, sem mesclar; a chamada seguinte retoma e mescla | `EsperarRotulo.test_catraca_parada_no_rotulo_sai_6_e_a_proxima_chamada_retoma_e_mescla` | rótulo ausente + nada rodando | passou; vermelho na base |
| P6 do `--promover` com `catraca` ausente e conferência verde que espera o rótulo sai 6 sem mesclar, e retoma | `PromoverEsperaRotulo.test_p6_com_a_catraca_parada_no_rotulo_sai_6_sem_mesclar_e_retoma` | check-run `catraca` ausente | passou; vermelho na base |
| Não sai 6 com a conferência rodando | `EsperarRotulo.test_com_a_conferencia_da_catraca_rodando_nao_sai_6`, `PromoverEsperaRotulo.test_p6_com_a_conferencia_da_catraca_rodando_nao_sai_6` | catraca em andamento | passou |
| Não sai 6 com o rótulo já no PR | `EsperarRotulo.test_com_o_rotulo_ja_no_pr_nao_sai_6_e_espera_a_catraca_do_rotulo` | rótulo presente | passou |
| Não sai 6 sem o pedido do rótulo (catraca ausente por outro motivo) | `PromoverEsperaRotulo.test_p6_com_a_catraca_ausente_sem_o_pedido_do_rotulo_nao_sai_6` | falta do `(conferência verde, falta rótulo)` | passou |
| I-013 (sem `--esperar-rotulo`) preservado, com o código 6 no teste do `--esperar-rotulo` | `tests/test_fechar_rotulo_perdido.py` | regressão | passou |

## Cenários e resultado real
Vermelho antes do verde (`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho b190a739d557fcd84cfdfa4c70da955e064283e9 --modulos test_fechar_espera_rotulo_para`):
```
vermelho: base=b190a739d557 head=284961505d23 módulos=test_fechar_espera_rotulo_para (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-espera-rotulo-para.md, docs/fechamento-integrador.md
...EsperarRotulo.test_catraca_parada_no_rotulo_sai_6_e_a_proxima_chamada_retoma_e_mescla · H=ok · B=falha · prova (asserção)
...PromoverEsperaRotulo.test_p6_com_a_catraca_parada_no_rotulo_sai_6_sem_mesclar_e_retoma · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=4; prova (asserção)=2
```
Os 4 que passam na base são guardas negativas (não deve sair 6), proteção de regressão contra os mutantes M1 a M6.

Verde local no head (`cd tests && python3 -m unittest test_fechar_espera_rotulo_para test_fechar_rotulo_perdido`): 19 testes, OK.

Cobertura: `bin/forge-mutante --cobertura --base b190a739...` sai `não coberto: bin/forge-fechar` (a ferramenta não lê shell). Conferência manual das linhas de guarda do diff contra os 7 mutantes: `if` do passo 4 (M1 a M3, linha 2486), `if` de `checks_do_head_verdes` (M4, 1252), awk de `catraca_parada_nos_runs` (M5 e M6, 669), `exit 6` (M7, 664). Todas cobertas; o `if` do passo 6 usa a mesma função.

Mutação (`FORGE_SUITE_PROCS=1 bin/forge-mutante tests/mutantes/v049-fechar-espera-rotulo-para.json`, rc=0):
```
M1 · morreu · bin/forge-fechar:2486
M2 · morreu · bin/forge-fechar:2486
M3 · morreu · bin/forge-fechar:2486
M4 · morreu · bin/forge-fechar:1252
M5 · morreu · bin/forge-fechar:669
M6 · morreu · bin/forge-fechar:669
M7 · morreu · bin/forge-fechar:664
```
Nenhum sobrevivente. Suíte inteira não rerrodada (CI do head).
