---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fixtures-libera-velhas
commit: bf0937f94ab661cced295082396a0f889bf27c9d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 fixtures libera velhas (E14.808, PR 1067)

- ci: bf0937f94ab661cced295082396a0f889bf27c9d verde
- `gh pr checks 1067` no head: suíte partes 1 a 5, instalação, verificações longas, pareceres, passos, teto de pulados, `catraca` e `catraca (conferência)` concluídos e verdes; só `bateria (espera parecer)` pendente, que espera este parecer.
- Clone próprio de revisão, no head. O diff do PR não muda guarda (`bin/forge-testes` só soma o módulo às listas), então não há mutante declarado.

## Revalidação delta da volta 2 (E14.838, head bf0937f9)
- `forge-check parecer delta`: no domínio do QA só `docs/engineering/v048-fixtures-libera-velhas.md` (o levantamento passa para o fim dele); `docs/qa/fixtures-libera-velhas.md` foi removido. Sem mudança em código, teste ou guarda: sem mutante.
- A4 resolvido: `docs/qa/` não tem mais o levantamento, então o portão não lê segundo parecer de QA. `forge-check docs --base develop` sai `docs: ok`.
- CI: `gh pr checks 1067` no head bf0937f9 (confere com `gh pr view`): suíte partes 1 a 5, instalação, verificações longas, pareceres, passos, teto de pulados, `catraca` e `catraca (conferência)` verdes; só `bateria (espera parecer)` pendente, que espera os pareceres.
- Local: `bin/forge-testes tests/test_fixtures_libera_velhas.py` · `Ran 1 tests ... OK`.

## Revalidação delta da volta 1 (E14.825, head e8efda30)
- `forge-check parecer delta`: no domínio do QA só o docstring de `tests/test_fixtures_libera_velhas.py` (aponta `docs/engineering/v048-fixtures-libera-velhas.md`, que existe): A3 resolvido.
- A1 resolvido: `docs/qa/fixtures-libera-velhas.md` com frontmatter `tipo: qa`; `forge-check docs --base develop` sai `docs: ok`.
- A2 resolvido: "Como se mantém" e "Provas" do levantamento agora dizem que a decisão substitui o texto e que o teste e a tabela `HOJE` não existem mais.
- CI: `gh pr checks 1067` no head e8efda30: suíte partes 1 a 5, instalação, verificações longas, passos, `catraca` e `catraca (conferência)` verdes; `bateria` e `bateria (pareceres)` esperam os pareceres.
- Local: `bin/forge-testes tests/test_fixtures_libera_velhas.py` · `Ran 1 tests ... OK`; as 4 fixtures legítimas seguem na pasta. Sem guarda mudada, sem mutante.

## Critério → teste → resultado
Sem UX; critérios do pedido (E14.800): só as 4 legítimas ficam e liberam; as obsoletas saem; o módulo entra nas listas do `forge-testes`.
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| as 4 fixtures legítimas liberam (rc 0, stderr vazio) | `test_mp1311_conformidade_destino_libera_as_legitimas` | fixture que voltar a barrar | passou (OK, 1 teste) |
| só as legítimas ficam na pasta | mesmo teste (lista exata) | fixture a mais na pasta | passou; com `extra-libera.json` copiada para a pasta, o teste cai (lista difere) |
| guarda contra pasta vazia | `minimo(..., 4, branch)` no mesmo teste | pasta renomeada ou esvaziada | passou |
| módulo roda no filtro dirigido | `test_testes_tocados` (CI, partes da suíte verdes) | módulo fora de `FORGE_CHECK` | passou no CI |

## Provas
- Vermelho (`bin/forge-testes --vermelho ed37f103e228d79a6f267921e9e665acf469b72d --modulos test_fixtures_libera_velhas`): `vermelho: base=ed37f103e228 head=80190aeee31b módulos=test_fixtures_libera_velhas` · `H=ok · B=falha · prova (asserção)` · `contagem: prova (asserção)=1`.
- Mutação à mão no diff: fixture extra na pasta faz o teste falhar (`Lists differ ... 'extra-libera'`); removida em seguida, árvore limpa.
- Local: `bin/forge-testes tests/test_fixtures_libera_velhas.py` · `Ran 1 tests ... OK`.
