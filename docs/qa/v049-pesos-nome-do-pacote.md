---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pesos-nome-do-pacote
commit: 5d59c8d952387a1b9bd3c7c63c6c5d0bffe8e649
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049-pesos-nome-do-pacote (PR 1419, E1.1648)

- ci: 5d59c8d952387a1b9bd3c7c63c6c5d0bffe8e649 verde

Escopo: `nome_no_plano` em `scripts/pesos-do-ci.py` e o teste `test_modulo_de_pacote_anotado_pelo_ultimo_nome_casa_com_o_do_plano`. Os commits depois do head (`882fe03d`, `8dc33bac`) só somam pareceres; o código não mudou.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Módulo de pacote casa pelo último nome com dono único | o teste novo (`evals.test_x` anotado `test_x`, 1 conjunto completo) | dono único | passou |
| Dois donos: não casa; nome exato do plano vale antes | o teste novo (`outro.test_x`; depois `test_x` exato) | dois donos (falha fechada), precedência | passou |
| Classe e teste de módulo não casam | o teste novo (subTests `Classe`, `test_z`, `test_w` sem dono) | classe, teste, sem dono | passou |
| Nome fora do alfabeto não chega ao casamento | o teste novo (`a:b` no plano) | alfabeto | passou |
| Unidade sem dono descarta a anotação inteira (M18/M19 do v047) | `test_anotacao_fora_do_formato_e_descartada_inteira` | sem dono | passou |

## Provas de QA
- `tests.test_pesos_do_ci` com `python3 -I`: OK; também com ambiente vazio (`env -i`), sem herdar o do CI (AR-4). O teste não chama subprocesso; o script lê só a API falsa (AR-5 sem ocorrência).
- `tests.test_testes_tocados`: 222 testes, OK (skipped=1). O módulo único alcançado pelo diff é `test_pesos_do_ci`; o suite-partes não mudou.
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_pesos_do_ci` -> `vermelho: base=c47babc86d60 head=5d59c8d95238`; `test_modulo_de_pacote_anotado_pelo_ultimo_nome_casa_com_o_do_plano · H=ok · B=falha · prova (asserção)`; contagem: prova (asserção)=1, demais 32 passam na base.
- Mutantes: o `bin/forge-mutante` recusou pela carga (`load1/nproc 1.00 no teto 0.75`, nada executado). Rodei os 6 à mão, um a um, em cópia da árvore, com `python3 -I`, e restaurei cada trecho. Controle verde. PN-M1 a PN-M6 morreram, todos pelo teste novo (PN-M4 também pelo teste do formato): PN-M1 1 falha, PN-M2 2, PN-M3 1, PN-M4 6, PN-M5 1, PN-M6 1. O M19 do `v047-ci-rapido-2.json`, reescrito neste PR (`unidade = nome if`), cai em `test_anotacao_fora_do_formato_e_descartada_inteira`.
- Cobertura declarada (`forge-mutante --cobertura --base origin/develop`): linhas 130, 131, 152 e 153 do script cobertas por PN-M2/M6, PN-M3, PN-M5 e PN-M4; nenhuma linha de guarda sem mutante.
- Janela de carga (cgroup sem `cpu.pressure`; `cpu.stat`): início usage_usec 42921426068, fim 43714063826; throttled_usec no fim 4493965751. Sem E2E nem teste de velocidade neste pedido.
