---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pesado-espera-relogio
commit: 2fdbab2cf52e529c12aa4a2b3ac34fdb171465a2
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v049-pesado-espera-relogio (E1.28, PR 1162)

- ci: 2fdbab2cf52e529c12aa4a2b3ac34fdb171465a2 verde

CI lido por `gh pr checks 1162`: suíte 1 a 10, teto de pulados, instalação, bateria (passos, pareceres, verificações longas, python 3.14), catraca e conferência, todos pass; só `bateria (espera parecer)` pendente (espera este parecer). Suíte não rerrodada aqui (ordem do dono).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Espera pelo relógio, volta lenta não estende o prazo | `EsperaPeloRelogio.test_a_volta_lenta_nao_estende_o_prazo` | prazo vencido | ok (mutantes M1 da spec 1 e M6 da spec 2 morreram) |
| Prazo abaixo do timeout do hook | `test_o_prazo_nunca_passa_do_timeout_menos_a_margem`, `test_o_espelho_do_timeout_e_o_do_hooks_json` | teto de 270 s | ok (M2) |
| Vencido: mutante e suíte dirigida recusam (exit 2); comum segue | `test_prazo_vencido_recusa_pelo_hook_e_o_comum_segue` | PELOS_ARGUMENTOS | ok |
| `python3 -W/-X` pesam | `test_python_com_opcao_que_leva_argumento_pesa` | opção com argumento | ok (M3, M4) |
| `bash -ec` e `--norc -c` pesam | `test_casca_com_opcao_junta_ou_longa_pesa` | opção junta e longa | ok (M5, M6) |
| `bash +o/+O ... -c` pesa | nenhum | opção com `+` | FALHA (A1) |
| O legítimo segue leve | `test_o_legitimo_segue_leve` | `--`, script antes do -c, texto ausente | ok |

## Mutantes (carga 7,80 abaixo de 8 na hora; as duas specs rodadas uma por vez)
Juntas, `bin/forge-mutante` das duas specs recusa: `spec inválida; nada foi executado. - id de mutante repetido entre as specs: M1, M2, M3, M4, M5, M6` (A2).
Spec 1 (rc=0): M1 a M8 morreram (M8 por erro do teste declarado, com o controle verde).
Spec 2 (rc=0): M1 a M6 morreram (M1 e M4 por erro do teste declarado).
Vermelho antes do verde (`forge-testes --vermelho`): não rodado, máquina carregada (ordem do dono); os mutantes mortos provam que os testes falham sem o código.

## Achados
- A1 (bloqueante) hooks/pesado.py:336 · `bash +o pipefail -c "bin/forge-mutante x.json"` e `+O extglob` voltam não pesados: `+o` está na tabela da casca (linha 52), mas `texto_do_c` para em palavra sem `-`; sem teste. Bug: docs/qa/bugs/v049-casca-mais-o-fura-o-pesado.md.
- A2 (bloqueante) tests/mutantes/v049-pesado-espera-relogio-2.json:1 · os ids M1 a M6 repetem os da spec 1; as duas specs do pedido não passam numa só rodada; renumerar (M9 em diante).

## Fora do escopo, só registro
`python3 -I -m unittest discover` não pesa (a opção é pulada e sobra `-m unittest discover`); anterior ao PR.
