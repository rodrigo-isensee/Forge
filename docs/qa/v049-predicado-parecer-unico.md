---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-predicado-parecer-unico
commit: 35d980ae6cb0ef9393f09e75c8012d0dbeb2de4f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 predicado-parecer-unico (PR 1442, E1.1885)

- ci: 35d980ae6cb0ef9393f09e75c8012d0dbeb2de4f verde

Escopo: `gh pr view 1442` confirma o head 35d980ae. O diff contra a develop traz o predicado único de parecer (módulo de pareceres em `bin/`, usado por `bin/forge-changelog` e `hooks/conformidade.py`), a autoria na sessão e a reversão do 1432. A prova completa é o CI do head (decisão do dono 13/12): todos os checks de bateria e suíte (partes 1 a 10) passam; fora o `catraca (espera rótulo)`, que espera o rótulo do dono.

## Vermelho antes do verde
`bin/forge-testes --vermelho 506a8c8849879deaa98415c6388fe250d2ea15c9 --modulos test_predicado_parecer,test_autoria_na_sessao`: `vermelho: base=506a8c884987 head=35d980ae6cb0`, rc=0. Contagem: prova (API ausente)=9, prova (asserção)=3, não prova (passa na base)=12. Os 12 que passam na base são ataques que já eram recusados e guardam a regressão (`AtaquesSeguemRecusados` e variantes de cópia fora da área); os testes de comportamento novo caem na base.

## Mutação no diff
`bin/forge-mutante tests/mutantes/v049-predicado-parecer.json tests/mutantes/v049-predicado-parecer-2.json tests/mutantes/v049-autoria-na-sessao.json`: M1 a M14 e AUS1 a AUS4 morreram; nenhum sobrevivente.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Predicado reconhece `.md` nas quatro pastas de parecer | `Predicado.test_md_nas_quatro_pastas_e_parecer` | extensão e pasta | passou |
| Fora das pastas, modelo com underline e ameaças/aceites de security não são parecer | `test_fora_das_pastas_nao_e_parecer`, `test_modelo_com_underline_nao_e_parecer`, `test_ameacas_e_aceites_de_security_nao_sao_parecer` | prefixo parecido, caixa, `..`, segmento vazio, ligação simbólica | passou |
| `forge-changelog` e a conformidade usam o mesmo predicado | `ChangelogUsaOPredicado`, `ConferirComLigacao` | ligação simbólica em `docs/reviews` exige fragmento | passou |
| Autoria registra na cópia do papel na área e recusa o resto | `AutoriaNaCopiaDoPapel`, `AtaquesSeguemRecusados` | clone aninhado, outro origin, fora da área, repositório nu, `.git` forjado | passou |

## Cenários e resultado real
Sem skip nem teste instável. Sem bug aberto.
