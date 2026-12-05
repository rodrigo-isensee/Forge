---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-rerun-tentativa
commit: 05079fcf7f3c8bc9699f1466dbe70ff7a97c06f8
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (PR 1211, E1.389)

- ci: 05079fcf7f3c8bc9699f1466dbe70ff7a97c06f8 verde
Check-runs do commit lidos pela API: `bateria (suíte verde, falta parecer)`, `bateria (python 3.14)`, as 10 partes da suíte, `catraca (conferência verde, falta rótulo)` e `instalação` em success; os demais, skipped (push na develop).

## Escopo
Diff `9329ef08..05079fcf`: `.github/workflows/catraca.yml` (a conferência exporta `tentativa: github.run_attempt`; o agregador exige a tentativa igual), 4 testes `RerunParcialNaoRepoeVerde` em `tests/test_catraca_rotulo_nao_cancela.py` e a spec `tests/mutantes/v049-catraca-rerun-tentativa.json`. Sem código de `bin/`, `hooks/` ou `.githooks/` no diff. Plano nascido do brief, sem especificação de UX (correção de CI); sem tela, sem acessibilidade aplicável.

## Critério → teste → resultado
| Critério (E1.389) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Tentativa 2 com a conferência da 1 sai vermelha | `test_tentativa_2_com_a_conferencia_da_1_sai_vermelha` | rerun parcial do agregador | passou; cai na base (prova) |
| Tentativa 1 com a conferência da 1 passa; conferência não verde segue vermelha | `test_primeira_tentativa_passa_e_conferencia_vermelha_segue_vermelha` | primeira tentativa; failure, cancelled, skipped | passou; passa na base (guarda de regressão, não prova) |
| Tentativa 2 com a da 2 passa | `test_tentativa_2_com_a_conferencia_da_2_passa` | rerun completo | passou; passa na base (guarda de regressão) |
| A conferência exporta a tentativa; o agregador segue sem token | `test_conferencia_exporta_a_tentativa_e_agregador_segue_sem_token` | saída exportada; `permissions: {}` | passou; cai na base (prova) |
| Saída ausente sai vermelha | sonda manual (abaixo) | saída vazia | passou |

## Vermelho antes do verde
Comando: `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 9329ef083765a422acd2d5f27b48aeb7b17d85d5 --modulos test_catraca_rotulo_nao_cancela`
```
vermelho: base=9329ef083765 head=05079fcf7f3c módulos=test_catraca_rotulo_nao_cancela (restrito por --modulos)
revertidos à base: .github/workflows/catraca.yml, changelog.d/v049-catraca-rerun-tentativa.md
mantidos no HEAD: tests/mutantes/v049-catraca-rerun-tentativa.json, tests/test_catraca_rotulo_nao_cancela.py
...test_conferencia_exporta_a_tentativa_e_agregador_segue_sem_token · H=ok · B=falha · prova (asserção)
...test_tentativa_2_com_a_conferencia_da_1_sai_vermelha · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=13; prova (asserção)=2
```
Nenhum teste cai no head (todos H=ok). Dois testes provam; os outros dois novos passam na base por desenho (guardam o caminho verde).

## Bordas sondadas (executando o passo do agregador pelo helper do teste)
Formato (conferência, tentativa da conferência, tentativa atual): (success,1,1) rc=0; (success,1,2) rc=1; (success,2,1) rc=1; (success,"",2) rc=1; (success,"",1) rc=1. Saída ausente nunca passa.

## Mutantes
Spec conferida contra o diff: as duas linhas de guarda mudadas (a igualdade das tentativas e a saída exportada) têm um mutante cada, RT-M1 e RT-M2; a linha de saída por falha da conferência não muda a decisão. Por ordem desta noite, `bin/forge-mutante` não rodou nesta máquina: RT-M1 e RT-M2 ficam sem execução até a integração (o diário). Sem saída colada, sem veredito de mutação.

## Suíte
Suíte inteira só no CI do PR (check-runs do commit acima). Aqui, só o módulo afetado, pelo comando do vermelho.
