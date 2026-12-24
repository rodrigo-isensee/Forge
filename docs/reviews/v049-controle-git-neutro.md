---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro
commit: 7b2a250a44e6e071446084dbaa44ad467c0ec91c
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049, leitura do git no controle, no decisor e no reuso da suíte (E1.3924)

## Achados
- A3 (bloqueante) bin/forge-testes:232 · a linha nova soma `test_controle_git_neutro` aos seis módulos, mas só o `forge_decisor` o usa, e `tests/test_testes_tocados.py:142` exige o plano exato do `FORGE_CHECK`: o teste falha em cinco casos e deixa vermelha a parte 1/10 da suíte no CI

## Sondas
- S1 · `tests.test_testes_tocados.Mapa.test_modulos_do_forge_check_rodam_os_testes_dele`, na minha cópia e no CI · espera: verde · obtido: 5 falhas, com `test_controle_git_neutro` a mais no plano

## Parecer
Revalidação do delta de `1e603c0` a `7b2a250` (três commits). Os dois achados anteriores fecharam e o código das leituras está certo. Reprovado só pela linha do mapa, que quebra um teste existente.

**A1 anterior: fechado.** `bin/forge_decisor.py:57` carrega o vizinho pelo caminho do arquivo e não mexe mais no `sys.path`. O teste novo põe outra pasta antes na busca e tem mutante próprio. A spec `v0480-d5-filtro-decisao.json`, vermelha na rodada anterior, passa no CI.

**A2 anterior: fechado.** A pasta apagada conta como vazia e o salvamento grava a remoção. Num repositório de brinquedo com o submódulo registrado no HEAD:

| No lugar do submódulo | `salvar` | Reuso da suíte |
|---|---|---|
| pasta cheia | `nao-verificavel` | não |
| pasta vazia | `nada` | sim |
| pasta apagada | `salvo` | não |
| link quebrado ou para pasta vazia | `recusado` | não |
| arquivo | `nao-verificavel` | não |

**A3, correção sugerida.** Tire o `decisor` da alternância da linha 232, que volta a ser só `FORGE_CHECK`, e dê a ele uma linha própria com `test_controle_git_neutro` a mais. Em `tests/test_testes_tocados.py`, separe o caso do `forge_decisor`, com o plano exato que ele passa a ter. Não ponha o teste dentro do `FORGE_CHECK`: `MapaDoForgeCheck` só aceita ali módulo que cita ou importa o `bin/forge-check`.

**O módulo comum serve ao controle, ao decisor e ao reuso da suíte sem mudar o resultado?** Sim, salvo as duas diferenças que o PR declara: quadro mudado só no índice sai `nada` em vez de `erro`, e submódulo de pasta cheia sai `nao-verificavel`. A terceira, da pasta apagada, sumiu com o A2.

**Corte de linhas em `bin/forge_controle.py`:** não muda o comportamento; a docstring diz o mesmo em menos texto.

afrouxamento real: não. O delta troca o modo de carregar um módulo, volta a salvar a remoção do submódulo, como na base, e alarga o mapa de testes. Nenhuma regra, recusa ou limiar sai, e nenhum teste perde verificação.

**Provas**
- `tests.test_controle_git_neutro`, `tests.test_forge_controle` e `tests.test_decisor`: 97 testes, OK.
- CI do head (run 51616132932): vermelhas a parte 1/10 da suíte, pelo A3, e a `bateria`, que a agrega; as oito specs de mutação do diff passaram.
