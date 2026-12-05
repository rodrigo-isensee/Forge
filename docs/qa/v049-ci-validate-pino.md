---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ci-validate-pino
commit: c4dea821315589ce771a494c7338004d33c33e65
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049-ci-validate-pino (E1.551, PR 1253)

- ci: pendente (o commit c4dea821 não tem check-run; o run do head do PR a01d283c tem `bateria (pareceres)` fail e as suítes 2 e 8 pendentes; sem verde não aprovaria)

Classe C (`.github/workflows/ci.yml`). Nenhum mutante rodado aqui (ordem do brief; a mutação é do CI). Testes afetados rodados à mão: `python3 -m unittest tests.test_ci_validate_pino tests.test_ci_local` → 85 OK.

## Achados
- A1 (bloqueante) tests/mutantes/v049-ci-validate-pino.json:11 · M1 (contador de avisos, ci.yml:598) sobrevive ao teste apontado: com "Found 2 warnings:" a cláusula de ci.yml:600 já reprova; falta caso de dois blocos "Found 1 warning:" só para :598 (confirma A1 do review).
- A2 (bloqueante) .github/workflows/ci.yml:600 · linha de guarda sem teste em que só ela reprove: "✘ Found N error" só aparece junto da falha final, que a cláusula :601 já barra; falta caso com aviso de bin/, "✘ Found 1 error:" e a última linha do --strict, e um mutante para :600.
- A3 (recomendado) .github/workflows/ci.yml:601 · o passo aceita qualquer rc diferente de 0 (testado rc 2 com a saída do aviso de bin/: sai 0); conferir `[ "$rc" = 1 ]` fecha a brecha de processo caído depois de imprimir o aviso.

## Vermelho antes do verde
`bin/forge-testes --vermelho d2dd4dd2aa753376e541534133faf54992af75fc --modulos test_ci_validate_pino`:
```
vermelho: base=d2dd4dd2aa75 head=a01d283c2e1f módulos=test_ci_validate_pino (restrito por --modulos)
revertidos à base: .github/workflows/ci.yml, changelog.d/v049-ci-validate-pino.md, docs/devops/v049-ci-validate-pino.md, docs/reviews/v049-ci-validate-pino.md
test_aviso_de_bin_aparece_no_log_e_nao_reprova · H=ok · B=falha · prova (asserção)
test_instalacao_da_validacao_usa_a_versao_do_time · H=ok · B=falha · prova (asserção)
5 outros (erro_real, outro_aviso_junto, outro_aviso_sozinho, passo_nao_usa_continue_on_error, validacao_limpa) · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=5; prova (asserção)=2
```
Saída 0: 2 provam, nenhum cai no HEAD. Os 5 que passam na base guardam a tolerância nova (a base reprovava tudo) e só valem com mutante por guarda: daí A1 e A2.

## Critério → teste → resultado
Sem especificação de UX; o critério é o do cartão CI-VALIDATE-PINO-ESCONDE-AVISO.
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| validate na versão do time (2.1.337) | test_instalacao_da_validacao_usa_a_versao_do_time | pino só no job de passos | passou, prova vermelho |
| aviso de bin/ visível no log e como anotação, sem reprovar | test_aviso_de_bin_aparece_no_log_e_nao_reprova | exatamente um aviso | passou, prova vermelho |
| validação limpa passa | test_validacao_limpa_passa | rc 0 | passou |
| outro aviso reprova (junto ou sozinho) | test_outro_aviso_junto_..., test_outro_aviso_sozinho_reprova | segundo aviso; aviso diferente | passou; M1 sobrevive (A1) |
| erro real com o aviso de bin/ reprova | test_erro_real_com_o_aviso_de_bin_reprova | última linha diferente | passou; :600 sem caso isolado (A2) |
| sem continue-on-error | test_passo_nao_usa_continue_on_error | n/a | passou |

## Bordas sondadas (script do passo, `claude` falso)
| Entrada | rc obtido |
|---|---|
| saída vazia, rc 1 / rc 2 | 1 / 2 (propaga) |
| aviso de bin/ com rc 0 | 0 |
| aviso de bin/ com rc 2 | 0 (A3) |
| aviso de bin/ + "✘ Found 1 error:" + falha final | 1 |
| aviso de bin/, sem newline final | 0 |
| aviso de bin/, linhas em branco depois da falha; CRLF; ANSI; indentação diferente | 1 (falha segura) |

## Parecer
Reprovado. O conserto funciona nas bordas sondadas e os 2 testes de conserto provam vermelho; faltam as provas das guardas novas (A1, A2). Cobertura: linha de guarda ci.yml:600 sem teste isolado. Volta ao autor.
