---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-autoria-teste-sandbox
commit: 0b707f5b7747dbe80a20ec4e5d05f78b49f3936b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: teste do sandbox para o registro de autoria (v052, E900.590, PR 1924)

O teste confere que os comandos listados, rodados no sandbox montado a partir dos dois arquivos de configuração versionados, não mudam o registro de autoria, e reprova quando a montagem não isola.

- ci: 0b707f5b7747dbe80a20ec4e5d05f78b49f3936b verde

afrouxamento real: não. O diff acrescenta teste, spec de mutação e fragmento de changelog; nenhuma asserção sai, `deny_write` devolve o mesmo valor, e nenhum hook, configuração, limiar, `teto_pulados` ou lista de testes que podem pular muda.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Comando no sandbox não muda o registro | `SandboxNegaEscrita`, os dois testes (20 casos por arquivo de configuração) | arquivo e cada pasta acima, até a casa | passou no CI |
| O teste cai se o comando alcança o registro | os mesmos casos, com `bwrap` falso que não isola | montagem sem isolamento | caiu: 20 casos em cada arquivo |
| Recusa sem execução não passa por proteção | controles do mesmo método, com `bwrap` falso que nada roda | sandbox que só recusa | caiu nos controles |
| Nada acima da pasta da máquina é liberado | `Estrutura.test_a_pasta_da_maquina_e_negada_e_nada_acima_dela_e_liberado` | raiz, casa e pasta de cima | passou aqui e no CI |

## Cenários e resultado real

### `bwrap` falso, em pasta temporária
Casa, projeto e `TMPDIR` fictícios, dentro do scratchpad da sessão. O falso entra só pelo `PATH` do processo do teste.

| Falso | O que rodou | Saída |
|---|---|---|
| ignora as montagens e roda o comando | só a conferência do registro, nos dois arquivos | `Ran 2 tests`, `FAILED (failures=40)`: os 20 casos de cada arquivo |
| ignora as montagens e roda o comando | `tests.test_sandbox_controle.SandboxNegaEscrita` inteiro | `Ran 2 tests`, `FAILED (failures=117)`, 40 deles em casos do registro |
| responde à sonda e recusa o resto sem rodar | só a conferência do registro, nos dois arquivos | `Ran 2 tests`, `FAILED (failures=7)`: só os controles (liberado gravável, casa gravável, hook com sandbox aberto) |

Com o primeiro falso, o registro fica alterado depois do primeiro comando que passa, e os casos seguintes comparam com o retrato original: eles caem, mas a mensagem de alguns é a da diferença herdada. O controle sem sandbox, que parte de uma cópia limpa por caso, passou em todos: cada comando alcança o registro por si.

### Os dois testes que montam o bubblewrap, no CI do `commit`
- Aqui, `tests/test_sandbox_controle.py`: `Ran 17 tests`, `OK (skipped=2)`; o `bwrap` não abre nesta máquina.
- No CI do `commit`, sem ler log: o passo `Testes do Forge (parte)` terminou em `success` nas 10 partes (API de jobs), não foi pulado; a divisão de `scripts/suite-partes.py` cobre todo `tests/test*.py`; e, com CI definido, `exigir` reprova em vez de pular (`tests/apoio_sandbox.py`). `teto de pulados (python 3.12)` em `success`.
- É prova por construção: a saída de cada teste não foi lida.

### Mutação
`mutação (specs do diff) (tests/mutantes/v052-autoria-teste-sandbox.json)` em `success` no `commit`. Não rodou aqui. O diff não muda linha de guarda: as guardas da spec são as dos dois arquivos de configuração.

### Vermelho antes do verde
`forge-testes --vermelho` não se aplica: a configuração que o teste confere é a mesma da base, só o teste é novo. A prova de que ele cai é a do `bwrap` falso acima e a da mutação.

## O que este parecer não cobre
- O sandbox do Claude Code não roda no teste: ele reproduz a montagem que a configuração descreve.
- Acessibilidade e E2E: o diff não tem interface.
