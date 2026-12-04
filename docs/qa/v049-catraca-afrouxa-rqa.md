---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-afrouxa-rqa
commit: 3d795a19cd91c5f47cdcb6278729c0111688ab4d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049-catraca-afrouxa-rqa (E1.230, PR 1187, conserto C1)

- ci: 3d795a19cd91c5f47cdcb6278729c0111688ab4d verde

CI do PR no head de código: verde, fora `bateria (espera parecer)`, que espera este parecer.

## Critério -> teste -> resultado
| Critério | Teste (`EsperaNaoEVermelho`) | Fronteira protegida | Resultado |
|---|---|---|---|
| (a) R-QA não declarado, sem rótulo, é defeito | `test_a_r_qa_nao_declarado_sem_rotulo_e_defeito` | sem rótulo | passa no head; cai na base |
| (b) o rótulo não libera o R-QA não declarado | `test_b_rotulo_nao_libera_o_r_qa_nao_declarado` (2 subcasos) | rótulo de outra regra, `XR-QA`, `R-QAx` | passa no head; cai na base (2 subcasos) |
| (c) R-QA declarado com rótulo passa | `test_c_r_qa_declarado_com_rotulo_passa` | caso legítimo | passa; passa na base de propósito (mata M1) |
| (e) marca sem ID, só protegido, com rótulo passa | `test_e_marca_sem_id_so_protegido_com_rotulo_passa` | marca sem ID | passa; passa na base de propósito (mata M3) |

## Vermelho antes do verde
`bin/forge-testes --vermelho 58124e9e --modulos test_catraca` deu "prova (asserção)=2, não prova=501". Para saber quais provam, rodei só os 4 testes com o `tests/catraca.py` de `58124e9e` numa cópia (`/root/.forge-contrib/wt/qa-base-cat/r`; saída em `/root/.forge-contrib/wt/qa-base-cat/saida.txt`): `Ran 4 tests, FAILED (failures=3)`. O (a) falha, o (b) falha nos 2 subcasos (`[afrouxa-regra: R-CONFORMIDADE x]` e `fix(R-QA)… R-QAx`), e (c) e (e) dão `ok`. Os 2 testes que provam são (a) e (b); (c) e (e) passam na base por serem os casos legítimos, a fronteira que o conserto não pode apertar demais.

## Mutantes e testes
- Mutantes M1 a M3 (`tests/mutantes/v049-catraca-afrouxa-rqa-2.json`): todos mortos (conferência anterior, sem sobrevivente).
- 49 testes do módulo: OK (conferência anterior no head).
- R-CUSTO e falha do git: fora do diff.

## Achados
Nenhum.
