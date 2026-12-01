---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-cartao
commit: ff74d1fef6422956600b55313370a661178c7165
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048-abrir-pr-cartao (PR 1079, E14.883)

- ci: ff74d1fef6422956600b55313370a661178c7165 verde

Escopo: diff contra a develop (`bin/forge-abrir-pr`, `tests/test_forge_abrir_pr.py`, spec de mutantes, fragmento de changelog). `--cartao ID` (repetível) grava `Cartão: ID` no corpo (QUADRO-ATUALIZADO-PELO-MERGE).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Pelo modelo, a linha entra em `O que muda`, sem repetir | `CartaoNoCorpo.test_pelo_modelo_o_que_muda_traz_a_linha_do_cartao_sem_repetir` | ID repetido | passou |
| Com `--corpo`, entra no fim só se falta | `test_com_corpo_a_linha_entra_no_fim_so_se_falta` | linha já presente | passou |
| Sem `--cartao`, corpo intacto | `test_sem_cartao_o_corpo_dado_segue_igual` | vazio | passou |
| ID inválido: saída 2, sem gh | `test_cartao_fora_da_forma_sai_2_sem_gh` | `-C`, espaço, `/`, 81 chars, vazio; 80 chars passa | passou |

Conferi a forma `[A-Za-z0-9][A-Za-z0-9._-]{0,79}` contra `cartoes_do_corpo` do `bin/forge-fechar`: idêntica, e a linha `Cartão: ID` fica fora da 1ª linha (título) que o fechar descarta.

## Vermelho antes do verde
`bin/forge-testes --vermelho e83f64032cd9abe99dbdc84648a92a3b41ecf99a --modulos tests.test_forge_abrir_pr`:
`vermelho: base=e83f64032cd9 head=ff74d1fef642 módulos=test_forge_abrir_pr`; provam (asserção, B=falha, H=ok): `test_cartao_fora_da_forma_sai_2_sem_gh`, `test_com_corpo_a_linha_entra_no_fim_so_se_falta`, `test_pelo_modelo_o_que_muda_traz_a_linha_do_cartao_sem_repetir`. `test_sem_cartao_o_corpo_dado_segue_igual` passa na base (guarda de regressão, esperado). Contagem: prova=3, não prova=26; nenhum cai no HEAD.

## Mutantes
Lista conferida contra o diff: cada condição nova (`if ruins`, `fullmatch`, `not in tem`, `dict.fromkeys`, `if novas`, `else: com_cartoes`) tem mutante.
`bin/forge-mutante tests/mutantes/v048-abrir-pr-cartao.json`: M1 a M6 · morreu (6/6); `spec=37eafd0d6734…`, `rev=ff74d1fef642`.

## Observação
Três linhas em branco antes de `class CartaoNoCorpo` no teste (cosmético, sem efeito).
