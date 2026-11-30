---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-espera-amarela
commit: d0db1568e1c1005457dfa4ff4b5d9846574fd56e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-espera-amarela (E14.676, volta 5, de 0567d10f a d0db1568)

- ci: d0db1568e1c1005457dfa4ff4b5d9846574fd56e verde

CI do PR 1041 no head d0db1568 (run 46342282668): suíte partes 1 a 5 de 5, bateria (passos, pareceres, python 3.14, verificações longas), instalação, catraca (conferência) e espera em andamento (Catraca) em success. Ficam pendentes só os que esperam o parecer ou o rótulo (`bateria (espera parecer)`, `espera em andamento (CI)`, `catraca (espera rótulo)`), fora da leitura (G3).

A2 da volta 4 (rótulo ou edição cancelando a perna CI) resolvido: o grupo de concorrência agora é `espera-<PR>-rotulo` para `labeled`/`unlabeled`/`edited` e `espera-<PR>-head` para `opened`/`synchronize`/`reopened`; o rótulo não cancela mais a espera do CI. Bug `docs/qa/bugs/v048-espera-cancela-perna-ci.md` corrigido. Teste novo `test_7b_...` e mutante E9 cobrem a interação.

## Cenários e resultado real
- `python3 -m unittest tests.test_espera_amarela`: 17 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-espera-amarela.json --base 0567d10f`: `base=0567d10f30a5618e521bff5e313b927ad75f13b8 mb=0567d10f... rev=d0db1568...`; E9 `morreu` (espera.yml:21; o test_7b cai sem o sufixo do grupo). Os mutantes E1 a E8 da spec seguem `morreu`.
- Vermelho: E9 morto prova que o teste novo cai sem a implementação.
- Limite documentado e aceito: o check run `catraca (espera rótulo)` segue verde ao lado do status amarelo (A4 do review).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Rótulo, retirada ou edição durante a espera do CI não a derruba | `test_7b_o_grupo_de_concorrencia_separa_rotulo_e_edicao_do_head` + mutante E9 | grupo de concorrência por classe do evento | passou |
| Demais critérios da volta 4 (pending, success, falha fechada, polling, fixação 1 a 9) | `tests.test_espera_amarela` (17) | inalterados no delta | passou |
