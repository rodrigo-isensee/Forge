---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-simplifica-mutantes-semaforo
commit: a6a2565ef798099bcec1ec377527563fdef5c42c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, módulo das fixtures de PID e do pesado (E900.617, PR 1930)

## Achados
- A1 (recomendado) tests/test_hooks_lote_pid.py:1 · O texto promete as fixtures que dependem do namespace, mas `agentes/reserva-grava-pid-e-sessao` e `agentes/inicio-sem-par-grava-pid-da-sessao` ficam fora: não têm `{pid_`. Sugestão: incluir `FIXTURES_DE_PID_E_SESSAO` na seleção ou ajustar o texto.

## Parecer
Aprovado, com uma recomendação que não devolve a entrega.

afrouxamento real: não. Nenhum teste, asserção, limite ou condição sai ou muda. O `tests/test_hooks.py` não está no diff, e as quatro fatias seguem com todas as fixtures. O módulo novo só acrescenta uma rodada, com mínimos próprios.

**1. O módulo duplica regra?** Não. A execução do lote, a execução da fixture, a pasta temporária e o critério `depende_de_pid_ou_trava` vêm por referência de `test_hooks.Hooks`, a mesma forma dos outros módulos que reaproveitam o lote. Só se repete o filtro de `prazo_de_producao`, uma condição de uma linha; hoje nenhuma fixture do lote o usa.

**2. Segue o `test_hooks` quando ele mudar?** Sim. Mudança no critério ou na execução vale nos dois, e fixture nova de `pesado` ou com `{pid_` entra sozinha. Se a seleção encolher, os mínimos reprovam: são iguais à contagem de hoje, 18 de `agentes` e 26 de `pesado`, sem fixture de outro hook.

**3. A entrada em `REAPROVEITAM_O_LOTE` só acrescenta rodada?** Sim. É um nome a mais na lista. Com `--listar`, o módulo aparece no plano de `hooks/agentes.py`, no de `hooks/pesado.py` e no de `tests/test_hooks.py`, e os outros módulos continuam lá. `test_test_hooks_pelo_caminho_roda_quem_reaproveita_o_lote_dele` cobra essa entrada.

**4. Conflita com o PR 1929?** Não. A junção simulada (`git merge-tree`) com o head dele, 8495d926029cb39578db951e014ead594c1874a3, sai limpa, e também com a develop em f19a8a960. Os trechos de `bin/forge-testes` são distantes.

**Sobre A1:** as duas fixtures continuam verificadas nas fatias do `test_hooks`, então não há perda de cobertura. O efeito é só no uso do módulo como atalho: ele não confere a gravação do pid na reserva nova nem no início sem par.

**Testes rodados aqui:**
- `tests.test_hooks_lote_pid`: 1 teste, OK em 17,6 s, com duas fixtures puladas porque o sandbox não lê o namespace de PID do processo pai. No CI nada pula.
- `tests.test_testes_tocados`: 256 testes, OK, 1 pulado pelo sandbox.

**Não verificado:** o vermelho com `sessao_morta` alterada, que o PR descreve, não foi repetido aqui. A suíte e a mutação são as do CI.

- ci: a6a2565ef798099bcec1ec377527563fdef5c42c verde
