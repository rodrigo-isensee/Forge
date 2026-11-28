---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-bateria-pareceres-amarela
commit: 9e04af0458c8d1b8d521756fb3189dc2937d9fd4
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 espera amarela da bateria (pareceres), E14.2

Obrigação: `tests/catraca.py` trata como espera (rc 3) o parecer `reprovado` cujo `commit:` o código já ultrapassou; o reprovado do código atual segue rc 1 (BATERIA-PARECERES-ESPERA-AMARELA).

CI: sem linha de verde gravada. No PR 971 as suítes 3.12 (partes 1 a 5), `bateria (python 3.14)` e `bateria (verificações longas)` ainda estavam pendentes quando li o `gh pr checks`; `catraca` e `catraca (conferência)` falham (esperam rótulo, fora do escopo do G3). Sem `- ci: <sha40> verde`, o aprovado seria recusado.

## Achados
- A1 (bloqueante) tests/catraca.py:2159 · Caminho `if not tocados` devolve espera para o reprovado velho, sem teste: o mutante E2 (trocar por `False`) e o E4 (`all` por `any`, 2158) sobrevivem. Os 3 testes novos usam sempre `hooks/novo.py` (arquivo sensível).
- A2 (bloqueante) tests/mutantes/v048-bateria-pareceres-amarela.json:1 · Linhas de guarda mudadas sem mutante declarado (`--cobertura`): catraca.py:2135, 2159 e 2167 (2181 sem trocas no nó). Em E1 (2135, sem `COMMIT.match`) e E3 (2167 para `False`) o resultado sobreviveu: sem teste, ou código inalcançável.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E14.2 reprovado de commit passado é espera (rc 3) | `EsperaNaoEVermelho.test_reprovado_de_commit_que_o_codigo_ja_passou_sai_3` | commit do parecer diferente do código atual | passou; vermelho provado (H=ok, B=falha) |
| E14.2 reprovado do código atual segue rc 1 | `test_reprovado_do_codigo_de_agora_segue_1` | commit igual ao head | passou; guarda, passa também na base (esperado) |
| E14.2 outro reprovado atual tira a espera | `test_reprovado_velho_com_outro_reprovado_atual_sai_1` | dois tipos de parecer, um atual | passou; guarda, passa na base (esperado) |
| E14.2 PR sem arquivo sensível, só reprovado velho | nenhum | sem `tocados` | sem teste (A1) |

## Vermelho antes do verde
`bin/forge-testes --vermelho 9479650b4b822b68656adaf20a714cf66e416ed7 --modulos tests.test_catraca` (saída 0):
```
vermelho: base=9479650b4b82 head=9e04af0458c8 módulos=test_catraca (restrito por --modulos)
tests.test_catraca.EsperaNaoEVermelho.test_reprovado_de_commit_que_o_codigo_ja_passou_sai_3 · H=ok · B=falha · prova (asserção)
tests.test_catraca.EsperaNaoEVermelho.test_reprovado_do_codigo_de_agora_segue_1 · H=ok · B=ok · não prova (passa na base)
tests.test_catraca.EsperaNaoEVermelho.test_reprovado_velho_com_outro_reprovado_atual_sai_1 · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=442; prova (asserção)=1
```
Os dois testes que passam na base são de guarda contra relaxar demais (rc 1 antes e depois); o M2 e o M3 os matam.

## Mutantes declarados
`bin/forge-mutante tests/mutantes/v048-bateria-pareceres-amarela.json` (rev=9e04af0458c8):
```
M1 · morreu · tests/catraca.py:2104
M2 · morreu · tests/catraca.py:2137
M3 · morreu · tests/catraca.py:2181
```
Mutantes meus (spec fora da branch, 4 mutantes), `bin/forge-mutante` no mesmo rev:
```
E1 · sobreviveu · tests/catraca.py:2135   (valor == "reprovado" sem fc.COMMIT.match)
E2 · sobreviveu · tests/catraca.py:2158   (if not tocados: retorno de espera trocado por False)
E3 · sobreviveu · tests/catraca.py:2166   (if pedidos and not achados: retorno de espera por False)
E4 · sobreviveu · tests/catraca.py:2158   (all por any no retorno de if not tocados)
```
`--cobertura --base 9479650b...`: `sem mutante` em 2135, 2159, 2167 e 2181 (M3 "sai do nó da condição").

## Cenários e resultado real
Diff conferido contra a obrigação: só `tests/catraca.py`, `tests/test_catraca.py`, dois JSON de mutantes e o fragmento de changelog. Os três testes novos nascem da obrigação E14.2. O M14 do `v0481-espera-amarela-3.json` foi atualizado para o novo texto da linha (cobertura 2182, coberta).
Para aprovar: um teste do reprovado velho sem arquivo sensível (A1), mutantes ou teste para as linhas 2135, 2159 e 2167 (ou equivalente justificado, A2), e CI das suítes verde no head.
