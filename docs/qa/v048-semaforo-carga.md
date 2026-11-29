---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-carga
commit: 4d346578dd6e64fdf01a7fa26b150bdab1272886
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 (O7 PR2, admissão do hook pesado por `livre()`), volta 1

Revalidação incremental (E14.349), PR #1005, delta 13ab9840..4d346578 (`forge-check parecer delta`: `bin/forge-status`, `docs/hooks.md`, `hooks/pesado.py`, `tests/mutantes/v048-semaforo-carga.json`, `tests/test_maquina.py`). O A1 da 1ª rodada (leitura dupla em `tem_folga`) está fechado.

- ci: 4d346578dd6e64fdf01a7fa26b150bdab1272886 verde

CI do head lido em `gh pr checks` (PR #1005, head 4d346578): suíte 1 a 5 de 5, bateria (passos, pareceres, verificações longas, python 3.14), instalação, teto de pulados e árvore já provada, todos `pass`. Fora a regra: `catraca` e `bateria (espera parecer)`.

## Achados
- A1 (recomendado) tests/test_maquina.py:317 · test_folga_le_o_estado_da_maquina_uma_vez_so cai na base por KeyError (o próprio defeito), não por asserção: `forge-testes --vermelho` dá `B=erro · sem veredito`, rc 2. Pedir self.fail ao KeyError; cartão, não bloqueia.

## Critério → teste → resultado
Escopo do brief: delta da volta 1.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `tem_folga` decide sobre uma leitura só (corrida entre projetos) | `FilaPesada.test_folga_le_o_estado_da_maquina_uma_vez_so` | 2ª leitura `{}`, vez some | passou no head; na base `KeyError` (A1) |
| M7 e M8 (leitura única e `outras_vezes` com o estado lido) | spec `tests/mutantes/v048-semaforo-carga.json` | n/a | os dois morreram |
| Status sem o total de vagas | `SemProjeto.test_sem_projeto_diz_nenhum_e_mede_a_maquina`, `UmProjeto.test_tarefa_pesada_viva_conta` | texto `(admissão pela carga)` | passou; `prova (asserção)` na base |
| Doc do hook com a admissão pela carga | leitura de `docs/hooks.md` | n/a | coerente com o código (0,75 por núcleo, piso + 4 GB, 15 s, teto 240 s) |

## Cenários e resultado real
- Vermelho (`bin/forge-testes --vermelho 13ab9840e --modulos test_maquina`): `vermelho: base=13ab9840e1f3 head=4d346578dd6e`; os dois testes do status `prova (asserção)`; `test_folga_le_o_estado_da_maquina_uma_vez_so` `H=ok · B=erro · sem veredito` (rc=2). À mão, com o `hooks/pesado.py` da base: `KeyError: '/p/.forge/run'`; no head: `OK`. Falha na base pelo defeito, mas por erro: A1.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-semaforo-carga.json --base 13ab9840e`, `base=13ab9840e1f3`, rev 4d346578dd6e): M1 M2 M3 M5 M6 M7 M8, todos `morreu`.
- `bin/forge-status` sem `vagas`, sem outro uso no arquivo.
- Acessibilidade e E2E: n/a (hook sem interface).
- A3 do review (variáveis de teste) segue para cartão, fora deste delta.
