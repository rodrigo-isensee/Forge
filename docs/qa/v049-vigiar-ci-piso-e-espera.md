---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-vigiar-ci-piso-e-espera
commit: e6e6d153d884625f748fc208ee49c9e5774e1edf
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-27
---
# QA: v049 vigiar-ci-piso-e-espera (E1.4136, PR 1840)

- ci: e6e6d153d884625f748fc208ee49c9e5774e1edf verde

Run 52125701548 (headSha e6e6d153): `gh pr checks 1840` com 27 pass, 5 skipping e 2 pending (o status de espera e o exigido que esperam o parecer). Suíte e mutação são as do CI; local, só `tests/test_vigiar_ci*.py`.

Aprovado: nenhum caso exercitado deu verde sem os obrigatórios conhecidos, e as esperas com lista vazia, parcial ou check preso terminaram. O A1 é defeito provado de severidade baixa (erra para o lado seguro, sequência rara): vira cartão (`R-QA`), não devolve. Não é item de negócio.

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:365 · A conta da parcial soma leituras verdes com mergeable UNKNOWN e nada faltando: 31 com exigido ausente e 9 UNKNOWN dão `fim=incerto` sem faltante, apesar de o contrato dizer exigido ausente. Contar só com `faltam` não vazio. Reproduzido.
- A2 (recomendado) bin/forge-vigiar-ci:157 · Sem ruleset, 404 `Required status checks not enabled` (proteção sem check exigido) conta como não lida: o verde vira `fim=incerto`. Reproduzido no gh falso; que o GitHub responde essa mensagem nesse caso não foi verificado ao vivo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Não diz verde sem a lista obrigatória | Incerto.test_exigidos_desconhecidos_nunca_dao_verde; sonda (403, 404, tudo SKIPPED) | ruleset vazio e proteção não lida | passou; vermelho na base |
| Não espera sem fim com lista parcial | Incerto.test_lista_parcial_ate_o_teto_sai_incerto_4_e_diz_o_que_faltou | 40.ª leitura | passou; vermelho na base; ver A1 |
| Não espera sem fim com check preso | Incerto.test_check_que_nunca_termina_sai_incerto_4_no_prazo | 719 e 720 leituras | passou; vermelho na base |
| Não espera sem fim com lista vazia | VigiarCi.test_lista_de_checks_vazia_ate_o_teto_sai_erro_2 | 20 leituras | passou (já estava na base) |
| A conta da parcial zera | Incerto.test_check_em_andamento_ou_lista_vazia_zera_a_conta_da_parcial | 39 + 1 + 39 | passou |
| Não afrouxa | diff de tests/test_vigiar_ci.py: só adições | n/a | passou |

## Cada fim, com o gh falso dos testes do PR
| Caso | rc | Leituras | Saída |
|---|---|---|---|
| verde | 0 | 1 | `fim=verde` |
| vermelho | 1 | 1 | `fim=vermelho: testes` |
| conflito | 1 | 1 | `fim=conflito` |
| MERGED / CLOSED | 0 / 1 | 1 | `fim=MERGED` / `fim=CLOSED` |
| espera do parecer | 3 | 1 | `fim=espera: bateria (suíte verde, falta parecer)` |
| gh sem objeto; ruleset ilegível | 2 | 1 | `fim=erro: ...` |
| nenhum check | 2 | 20 | `fim=erro: nenhum check depois de 20 leituras` |
| mergeable UNKNOWN | 2 | 10 | `fim=erro: mergeable UNKNOWN ...` |
| incerto, parcial | 4 | 40 | nomeia `bateria, catraca` |
| incerto, prazo total | 4 | 720 | nomeia o em andamento e o que faltou |
| 31 parciais + 9 UNKNOWN + MERGEABLE (A1) | 4 | 40 | `fim=incerto: 40 leituras seguidas sem check em andamento` |
| 30 parciais + 9 UNKNOWN + MERGEABLE (controle) | 0 | 40 | `fim=verde` |

## Vigia real no PR 1840
`bin/forge-vigiar-ci 1840` no head e6e6d153, 27/12 15:36 UTC: `fim=espera: bateria (suíte verde, falta parecer)`, rc=3, em 3 s. É o esperado sem o parecer. Os tetos de 40 e 720 não foram exercitados com PR real.

## Projeto sem ruleset
| Proteção da branch de destino | Antes | Agora |
|---|---|---|
| `Branch not protected` | verde | verde (sem mudança, só com os checks que apareceram) |
| 403 ou 404 `Not Found` (token sem admin) | aviso e verde | aviso e `fim=incerto` (4); `--exige` devolve o verde |
| 404 `Required status checks not enabled` | aviso e verde | aviso e `fim=incerto` (A2) |
| com contextos exigidos | pelos contextos | igual; a parcial agora tem teto |

Vermelho continua vermelho nos casos sem lista. Nenhum script, hook ou workflow encontrado lê o código de saída do vigia.

## skills/esperar-estado/envio-longo.md
Mudança necessária e certa: o texto anterior dizia que a espera com check no rollup não tinha teto e não citava o incerto, o que passou a ser falso. Os tetos (40, 720, 20), o código 4 e o `--exige` conferem com o código. A frase do exigido ausente na 40.ª leitura só diverge no caso do A1, que é do código. Na lista `Saída:` do mesmo trecho o `fim=incerto` (4) não se repete; está nos dois parágrafos acima dela.

## Evidência
- `python3 -m unittest tests.test_vigiar_ci tests.test_vigiar_ci_manifesto`: Ran 74 tests in 68.701s, OK.
- Vermelho (`bin/forge-testes --vermelho 4609186391569abcc9a4f82e0c175447982ee6c3 --modulos test_vigiar_ci`), rc=0:
  - `vermelho: base=460918639156 head=e6e6d153d884 módulos=test_vigiar_ci (restrito por --modulos)`
  - `revertidos à base: bin/forge-vigiar-ci, changelog.d/v049-vigiar-ci-piso-e-espera.md, skills/esperar-estado/envio-longo.md`
  - `contagem: não prova (passa na base)=63; prova (asserção)=3` (os três da classe Incerto)
- Mutação: os jobs `mutação (specs do diff)` das três specs de `tests/mutantes/v049-vigiar-ci-piso-e-espera*.json` passaram; o log tem 23 linhas `morreu` e nenhum sobrevivente (8, 7 e 8), com `rev=1438f102527196240c52aa0c4620d0a1a4471dae` sobre `base=899c03fe04a756b113aa6693b7a466869828af98`.
- `bin/forge-mutante --cobertura --base 4609186391569abcc9a4f82e0c175447982ee6c3`, rc=0: as linhas de condição mudadas saem `coberta`.
