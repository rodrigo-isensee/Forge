---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-nao-cancela-catraca
commit: 9c17959d43ce4bfa5db024a30d73a093f1d45fa0
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 LIMPEZA-CANCELA-CATRACA, delta E14.1401 (E14.1432)

Delta desde 7731ecc2 (parecer anterior aprovado, E14.1395) até 9c17959d. O GitHub Actions está em queda parcial e o CI do head não rodou: sem a linha de CI; a suíte inteira fica para o check bateria quando o CI voltar.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhuma limpeza cancela a Catraca (DECISÃO DO DONO 02/12 14:05) | test_nenhum_evento_cancela_a_rodada, test_nenhum_passo_cancela_run_da_catraca, test_ha_um_unico_workflow_que_cancela_e_so_o_ci | cancel-in-progress false, único cancelador é o ci.yml | passou |
| Conferência vermelha com rodada mais nova no mesmo head | test_conferencia_sai_vermelha_com_rodada_mais_nova_no_mesmo_head | id maior, falha fechada da API, exit 1, sem if nem continue-on-error | passou; mutantes M3 e M4 morrem |
| O passo novo é o último da conferência | test_passo_da_rodada_nova_e_o_ultimo_da_conferencia | passo não pode ser seguido de outro que o contorne | passou; cai na base; M5 morre |
| Teste protegido trocado pela regra nova | test_catraca_rotulo_nao_cancela (docstring e asserções) | modelo em série, evento mais novo decide | passou; o A1 do parecer anterior está resolvido (docstring atualizado) |

## Cenários e resultado real
- Diff do delta lido: catraca.yml ganhou só o passo "Rodada mais nova no mesmo head decide" no fim da conferência; falha fechada (API sem leitura vira exit 1) e a rodada velha só reprova, nunca aprova mais. O agregador catraca não mudou. Nada afrouxa.
- Testes rodados por mim: python3 -m unittest tests.test_catraca_limpeza_nao_cancela tests.test_catraca_rotulo_nao_cancela → Ran 18 tests, OK.
- Vermelho antes do verde: bin/forge-testes --vermelho 351dd0939 --modulos tests.test_catraca_limpeza_nao_cancela,tests.test_catraca_rotulo_nao_cancela → "contagem: não prova (passa na base)=10; prova (asserção)=7; prova (exceção)=1". Nenhum teste cai no HEAD.
- Mutação: bin/forge-mutante tests/mutantes/v048-limpeza-nao-cancela-catraca.json → M1, M2, M3, M4, M5 todos "morreu"; M3 a M5 cobrem as linhas de guarda novas (id maior, exit 1, último passo). A --cobertura --base 7731ecc2 diz "não coberto: catraca.yml" por a ferramenta não ler YAML (limite dela; M3 a M5 cobrem). Spec antiga v048-rotulo-nao-cancela-catraca.json retirada (obsoleta; a atual a substitui).
- Limite: o comportamento real da fila do GitHub e a consulta da API de runs por head_sha só se provam no CI de um PR real; aqui estão modelados em teste de texto. Sem CI do head, não afirmo CI verde.
- Observação sem bloqueio: o rerun de uma rodada velha com rodada mais nova no head sai sempre vermelho, pelo desenho (a nova decide); recuperar é reexecutar a mais nova.
