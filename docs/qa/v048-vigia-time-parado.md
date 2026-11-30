---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-time-parado
commit: c4eba279a0a2a36ff0431e6f9d25e24ccd07421e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 vigia time parado, volta 2 (delta 70eb121b..c4eba279)

- ci: c4eba279a0a2a36ff0431e6f9d25e24ccd07421e verde

CI do head: `gh pr checks` do PR 1024, run 46309236672 com `headSha` c4eba279, `success`; tudo `pass` fora os `skipping` de push na develop.

## Delta lido (`forge-check parecer delta`)
Domínio do QA: `hooks/vigia.py`, `tests/test_hook_vigia.py`, as duas specs de mutantes, `changelog.d`. `_varredura` e `prs_dispensados` leem o trecho numa passada (regex na ordem do texto, marca negada engolida, último `#n` guardado); `findall` e `_NUMERO_DO_PR` saíram; negação por não, nao ou nunca até duas palavras antes, com espaço ou hífen.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A marca dispensa só o último #n antes dela | MarcaDoProprioPr.test_marca_vale_para_o_pr_logo_antes | dois PRs no trecho | passou; M5 e M15 morrem |
| Marca sem #n antes não dispensa | MarcaDoProprioPr.test_marca_sem_pr_antes_nao_dispensa | trecho sem #n | passou; M14 morre |
| Negação até duas palavras, sem acento, hífen | MarcaDoProprioPr.test_negacao_ate_duas_palavras_antes_e_sem_acento_nao_dispensa | 0, 1 e 2 palavras entre | passou (falha na base); M6 morre |
| Negação longe (3+ palavras ou outro trecho) não cala | MarcaDoProprioPr.test_negacao_longe_da_marca_nao_a_cala | limite de duas palavras | passou |
| Varredura linear, 400 KB em menos de 1 s | VarreduraLinear.test_linha_de_400_kb, _100_kb, test_negacoes_repetidas | linha enorme | passou (400 e 100 KB falham na base) |

Sondas minhas (fora do repositório), todas no lado seguro: `NÃO mesclado`, `Não foi mesclado`, `nunca  mesclado` (dois espaços) e `não mesclado e mesclado` não dispensam; `não tem como estar mesclado` (3 palavras) dispensa, que é o limite declarado.

## Provas
- `python3 -m unittest tests.test_hook_vigia tests.test_hook_vigia_f4`: 62 testes, OK.
- `bin/forge-mutante --processos 2` com as duas specs: M1 a M15 `morreu` (M4 com `(erro)`: o teste dá erro sob o mutante e passa sem ele). Saída 0.
- `bin/forge-testes --vermelho 70eb121b --modulos tests.test_hook_vigia`: rc 0; provam (falham na base) test_negacao_ate_duas_palavras..., test_linha_de_100_kb e test_linha_de_400_kb. `test_negacoes_repetidas` passa na base (a regex da volta 1 já era linear nesse caso): vale como guarda, não como vermelho.
