---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-bateria-pareceres-amarela
commit: 35ea891235dc7844814674ab2a5247683027a632
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 espera amarela da bateria (pareceres), E14.2, delta da volta 1 (9e04af04..35ea8912)

Obrigação: só o motivo `desatualizado: ... mudou depois do parecer` entra em `velhos` (espera, rc 3); commit inexistente, `não comparei` e commit só de parecer voltam a rc 1 (AQ-5); `so_velhos` é a condição única; sondas S1-S3 e A1 do review e da segurança.

CI: sem `- ci: <sha40> verde`. O head do PR andou para 4843f16d (só parecer de segurança em docs/security/); os runs de 35ea8912 tinham as suítes 3.12 (1 a 5) pendentes e `catraca (conferência)` em falha (rótulo `afrouxa-regra`, fora do G3). No novo run as checagens seguem pendentes. Sem verde das suítes no `commit:`, o aprovado seria recusado.

## Achados
- A1 (bloqueante) tests/catraca.py:2138 · O pedaço `and "mudou depois do parecer" in veredito[1]` não tem teste: o mutante Q1 (tirá-lo, `não comparei` vira espera) sobrevive à classe EsperaNaoEVermelho inteira. M2 só troca a linha toda por `if True`. Teste (com `arquivos_divergentes` falhando) ou equivalente justificado.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| commit inexistente é defeito (rc 1) | `test_reprovado_de_commit_inexistente_sai_1` | sha de 40 zeros, com e sem arquivo sensível | passou; vermelho contra 9e04af04 |
| commit só de parecer é defeito (rc 1) | `test_reprovado_de_commit_so_de_parecer_sai_1` | AQ-5 | passou; vermelho contra 9e04af04 |
| `não comparei` é defeito (rc 1) | nenhum | `veredito[1]` sem "mudou depois" | sem teste (A1) |
| sem arquivo sensível, só velho é espera (rc 3) | `test_reprovado_velho_sem_arquivo_sensivel_sai_3` | `if not tocados` | passou; vermelho contra a base do PR |
| sem arquivo sensível, velho e atual é rc 1 | `test_reprovado_velho_e_outro_atual_sem_arquivo_sensivel_sai_1` | `all` de `so_velhos` | passou; guarda (passa nas duas bases), M7 o mata |
| QA velho com review e segurança aprovados é só espera | `test_qa_velho_com_review_aprovado_e_so_espera_sem_acusar_review_ausente` | `if pedidos and not achados` | passou; vermelho contra a base do PR |
| `riscos-aceitos` sem aceite é rc 1 (com e sem sensível) | `test_riscos_aceitos_sem_aceite_sem_arquivo_sensivel_sai_1`, `test_riscos_aceitos_sem_aceite_e_reprovado_velho_sai_1` | só `reprovado` vira espera | passaram; guardas, M5 mata o primeiro; o segundo sem mutante próprio |

## Vermelho antes do verde
`bin/forge-testes --vermelho 9479650b4b822b68656adaf20a714cf66e416ed7 --modulos tests.test_catraca` (saída 0):
```
vermelho: base=9479650b4b82 head=35ea891235dc módulos=test_catraca (restrito por --modulos)
tests.test_catraca.EsperaNaoEVermelho.test_qa_velho_com_review_aprovado_e_so_espera_sem_acusar_review_ausente · H=ok · B=falha · prova (asserção)
tests.test_catraca.EsperaNaoEVermelho.test_reprovado_velho_sem_arquivo_sensivel_sai_3 · H=ok · B=falha · prova (asserção)
```
`... --vermelho 9e04af0458c8d1b8d521756fb3189dc2937d9fd4 --modulos tests.test_catraca` (saída 0):
```
vermelho: base=9e04af0458c8 head=35ea891235dc módulos=test_catraca (restrito por --modulos)
tests.test_catraca.EsperaNaoEVermelho.test_reprovado_de_commit_inexistente_sai_1 · H=ok · B=falha · prova (asserção)
tests.test_catraca.EsperaNaoEVermelho.test_reprovado_de_commit_so_de_parecer_sai_1 · H=ok · B=falha · prova (asserção)
```
Dos 7 testes novos, 4 provam contra uma das duas bases; os 3 restantes (velho e atual sem sensível, os dois de `riscos-aceitos`) são guardas contra relaxar demais: passam nas duas bases, e M5 e M7 matam dois deles. O brief dizia "6 vermelhos na base": são 7 testes e 4 vermelhos.

## Mutantes
`bin/forge-mutante tests/mutantes/v048-bateria-pareceres-amarela.json` (rev=35ea891235dc, saída 0; a spec não tem M4):
```
M1 · morreu · tests/catraca.py:2104
M2 · morreu · tests/catraca.py:2138
M3 · morreu · tests/catraca.py:2187
M5 · morreu · tests/catraca.py:2135
M6 · morreu · tests/catraca.py:2164
M7 · morreu · tests/catraca.py:2148
M8 · morreu · tests/catraca.py:2172
```
`--cobertura --base 9479650b...`: 2104, 2135, 2138, 2148, 2187 e 2188 cobertas ("declarado, não provado"); sem linha `sem mutante`.
Mutantes meus (spec fora da branch, classe EsperaNaoEVermelho inteira):
```
Q1 · sobreviveu · tests/catraca.py:2138   (sem `and "mudou depois do parecer" in veredito[1]`)
Q2 · sobreviveu · tests/catraca.py:2148   (sem `bool(nao_aprovam) and` em so_velhos)
```
Q2: sem `nao_aprovam` não há violação, então a espera não vira rc 3; leio como equivalente, sem achado.

## Cenários e resultado real
Delta conferido: `so_velhos` única (os dois retornos a usam), A1 do review e da segurança fechados, S1-S3 presentes. Q1 é a única lacuna.
