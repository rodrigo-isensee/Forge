---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-contador-por-dia
commit: c7a0e7140ca0140be0f87defe1c21e0756c974ba
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 contador --por-dia (E14.268, PR 999, 1ª rodada)

- ci: c7a0e7140ca0140be0f87defe1c21e0756c974ba verde

## Achados
- A1 (recomendado) tests/test_forge_contador.py:375 · a classe RitmoPorDia foi acrescentada depois do bloco `if __name__ == "__main__"`; `python3 tests/test_forge_contador.py RitmoPorDia` dá AttributeError. Pelo unittest e pelo forge-testes roda; mover o bloco main para o fim.
- A2 (recomendado) tests/test_forge_contador.py:412 · test_dia_pelo_fuso_da_maquina cai na base por IndexError (splitlines()[0] de saída vazia), não por asserção: sai "sem veredito" no --vermelho (rc 2). Afirmar o stdout inteiro antes de indexar.

## Critério → teste → resultado
Sem docs/ux nem CA-n; a obrigação é a regra M2-REGISTRO-RITMO-DIA do pedido.
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| uma linha por dia com itens e PRs, mediana | test_dois_dias_dao_duas_linhas_com_os_prs | merge e squash, mediana par (1.5) | passou |
| commit sem #n vai a `fora:` e não conta | test_merge_sem_numero_sai_em_fora_e_nao_conta | sem número | passou |
| dia pelo fuso da máquina | test_dia_pelo_fuso_da_maquina | virada de dia (-03:00 vs UTC) | passou |
| desde a última marca | test_desde_a_ultima_marca | corte na marca | passou |
| --desde corta pela data, ignora a marca | test_desde_corta_pela_data_e_ignora_a_marca | data de corte | passou |
| marca no topo: zero dias | test_marca_no_topo_da_zero_dias | vazio | passou |
| --desde futuro sai 2 | test_desde_depois_de_hoje_e_recusado | logo após hoje | passou |
| --desde ilegível sai 2 | test_desde_ilegivel_e_recusado | formato | passou (passa também na base: o argparse recusa a opção desconhecida; não prova a mudança) |
| --desde sem --por-dia sai 2 | test_desde_sem_por_dia_e_recusado | combinação | passou |
| data ilegível do commit sai 2 com o sha | test_data_ilegivel_do_commit_e_erro_com_o_sha | dado corrompido | passou |

## Cenários e resultado real
Vermelho (`bin/forge-testes --vermelho 62d6f42f1c5d68e539b52269f274d5dc5e821883 --modulos test_forge_contador`): `contagem: não prova (passa na base)=36; prova (asserção)=8; sem veredito=1`. Dos 10 de RitmoPorDia: 8 provam por asserção, 1 passa na base (desde_ilegivel) e 1 erra na base (A2). Nenhum cai no HEAD (H=ok em todos).

Mutantes (`bin/forge-mutante tests/mutantes/v048-contador-por-dia.json tests/mutantes/v048-contador-por-dia-2.json`): M1 a M11, todos `morreu`, sem sobrevivente. Conferi a lista contra o diff: cada guarda nova (sem número de PR, --desde sem --por-dia, --desde futuro, marca, corte, data ilegível, fonte, número do PR) tem mutante.

CI do head: bateria, suíte 1 a 5/5, catraca e conferência verdes no mesmo sha; suíte não rerrodada localmente.
