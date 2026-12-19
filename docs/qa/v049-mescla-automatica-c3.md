---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c3
commit: 39d23f33b1672d8872510026551b8f909257c6c1
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049-mescla-automatica-c3 (E1.2784, PR 1586, revalidação da volta 5)

afrouxamento real: não (a volta só soma 3 mutantes à spec de testes; nenhum código de produção nem regra muda).

Revalidação só do delta de `8f759d1d8c85a6f77a6776693370bbeb564b4ad7` a `39d23f33b1672d8872510026551b8f909257c6c1` (`forge-check parecer delta`: só `tests/mutantes/v049-mescla-automatica-c3-2.json`, 30 linhas acrescidas). O resto do diff é de pareceres, fora do domínio do QA. O pedido do QA da volta 4 (declarar os mutantes das duas guardas novas e do `die`) está atendido.

- ci: 39d23f33b1672d8872510026551b8f909257c6c1 verde

## Critério → teste → resultado
| Critério (RB5, volta 4 e 5) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Escolha do parecer pelo `validar_documento` (`bin/forge-fechar:2647`) | `test_aprovado_contrato_zero_mais_novo_nao_vence_o_vigente_com_aceite_do_dono` | contrato 0, sem frontmatter | passa; mutante morreu |
| `if` dos pareceres divergentes (`bin/forge-fechar:2666`) | `test_pareceres_divergentes_da_mesma_branch_param_como_o_forge_check_pr` | aprovado e reprovado na mesma pasta | passa; mutante morreu |
| `die` da divergência (`bin/forge-fechar:2686`) | o mesmo teste | parada em vez de aviso | passa; mutante morreu |

Conferência da lista contra o diff da volta 4: as três linhas de guarda mudadas (2647, 2666, 2686) têm um mutante cada; nenhuma sem mutante, nenhum equivalente declarado.

## Evidência
- Mutantes, `bin/forge-mutante tests/mutantes/v049-mescla-automatica-c3-2.json --base 8f759d1d8c85a6f77a6776693370bbeb564b4ad7`, rc=0 (a 1ª tentativa recusou por carga acima do teto; a 2ª rodou com folga):
  - `base=8f759d1d8c85a6f77a6776693370bbeb564b4ad7 mb=8f759d1d8c85a6f77a6776693370bbeb564b4ad7 rev=39d23f33b1672d8872510026551b8f909257c6c1`
  - 12 mutantes da spec, todos `morreu` (inclui `bin/forge-fechar:2647`, `:2666` e `:2686`, os três novos).
- CI: `gh pr checks 1586` no head: suíte 1/10 a 10/10, instalação, mutação das duas specs, teto de pulados, catraca (conferência), bateria (passos, pareceres, python 3.14, verificações longas) verdes; só `bateria (espera parecer)` pendente, que espera o parecer.
- Vermelho antes do verde: não se aplica (sem teste novo nem de regra no delta; só a spec de mutantes).
- Janela de carga: não aplicável (não é teste de velocidade nem E2E).
