---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-marca-doutor
commit: 2bed7b2de36e9a05d8f80df0312c9c610b486ea0
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049 (PR 1656, PR-1b2, E1.3349, volta 1)

Testado só o delta `42b332d49..2bed7b2de`, a lista do `forge-check parecer delta`. Os testes são do autor. O parecer anterior (E1.3330, no head `42b332d49`) reprovou; os dois achados dele fecharam e o delta não trouxe outro.

- ci: 2bed7b2de36e9a05d8f80df0312c9c610b486ea0 verde
Lido nos check-runs do próprio sha e no `gh pr checks 1656`: tudo `success`, fora os `skipped` de push na develop e o `bateria (espera parecer)`, pendente. As duas execuções de `catraca` com falha (12:33 e 12:35) foram seguidas de execuções verdes no mesmo sha (12:38 e 12:39).

## Achados do parecer anterior

| Achado | Situação | Prova |
|---|---|---|
| A1, V1.1d (c): duas consultas divergentes gravavam `true` | fechado | `patch_sem_guarda` recebe a `ultima` que o doutor vai gravar (`bin/forge_versoes.py:156`, `hooks/doutor.py:104`) e dá `false` se a da segunda consulta for outra. Teste, mutantes e a sonda S1 abaixo. |
| A2: exceção da consulta sem teste no `erros.log` | fechado | `test_patch_sem_guarda_que_levanta_ou_devolve_lixo_grava_false` afirma `hook.erros`; o mutante da linha `hook.registrar_erro(falha)` morre. |

O texto do V1.1d (c) pede que não exista segunda consulta. Ela continua existindo, agora comparada, que é a correção que o A1 pediu. Tudo o que o registro grava (a `ultima` e o campo) fica provado pela mesma saída do segundo `ls-remote`, ou o campo dá `false`.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| V1.1d (c), pelo doutor | `test_patch_sem_guarda_false_se_a_ultima_muda_entre_as_duas_consultas` | tag que some entre as consultas | passou |
| V1.1d (c), pela função | `test_d_ultima_esperada_diferente_da_saida` | igual, omitida, maior, menor, vazia | passou |
| Exceção vai ao `erros.log` | `test_patch_sem_guarda_que_levanta_ou_devolve_lixo_grava_false` | consulta que levanta | passou |

Permissões e acessibilidade: `n/a` (hook sem interface; ninguém lê o campo).

## Cenários e resultado real

### Sonda S1 e `ultima_esperada` omitida
Remoto git real, funções de `consultar_versao` e `patch_sem_guarda_do_dia` de cada head, atual 0.50.0:
```
42b332d49 completa 0.50.2 True
42b332d49 S1-some 0.50.2 True
42b332d49 surge 0.50.2 True
2bed7b2de completa 0.50.2 True
2bed7b2de S1-some 0.50.2 False
2bed7b2de surge 0.50.2 False
omitida: saidas 30000 true 5726 diferentes da base 0
```
`S1-some`: a `v0.50.2`, sem marca, é apagada entre as duas consultas. `surge`: uma `v0.50.3` marcada é publicada entre elas; o campo agora dá `false` naquele dia (falha fechada). A última linha compara `patch_sem_guarda(url, atual)` sem o parâmetro, na base e no head, com `rodar_git` fingido em 30000 saídas geradas: o retorno é o mesmo em todas.

### Vermelho antes do verde
```
vermelho: base=42b332d49406 head=2bed7b2de36e módulos=test_doutor,test_versoes_marca_sem_guarda (restrito por --modulos)
revertidos à base: bin/forge_versoes.py, changelog.d/v049-versao-marca-doutor.md, docs/qa/v049-versao-marca-doutor.md, docs/reviews/v049-versao-marca-doutor.md, docs/security/v049-versao-marca-doutor.md, hooks/doutor.py
tests.test_doutor.PatchSemGuardaNoCache.test_patch_sem_guarda_false_se_a_ultima_muda_entre_as_duas_consultas · H=ok · B=falha · prova (asserção)
tests.test_versoes_marca_sem_guarda.SaidaFingida.test_d_ultima_esperada_diferente_da_saida · H=ok · B=erro · prova (exceção)
contagem: não prova (passa na base)=195; prova (asserção)=1; prova (exceção)=1
```
Saída 0. O erro na base do segundo é o parâmetro que ainda não existia. A asserção nova do `erros.log` passa na base, porque a linha já existia; quem a prova é o mutante.

### Mutantes declarados
```
base=42b332d4940667d2960f6d6b1151ebb4a1ab0850 mb=42b332d4940667d2960f6d6b1151ebb4a1ab0850 rev=2bed7b2de36e9a05d8f80df0312c9c610b486ea0
apoio de teste no diff: tests/test_doutor.py · todos os mutantes entram
forge-mutante: pedido=v049-versao-marca-doutor rev=2bed7b2de36e
```
`bin/forge-mutante` com as duas specs de `tests/mutantes/v049-versao-marca-doutor*.json`, saída 0: os 16 morreram, um deles por erro do teste (`hooks/doutor.py:105`).

`--cobertura --base fcc789a27`: as condições mudadas (`bin/forge_versoes.py:156`, `hooks/doutor.py:101` e `:108`) estão declaradas.
