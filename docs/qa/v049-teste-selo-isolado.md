---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-selo-isolado
commit: 88a1b94cedb24b7729acad56ac35d3b4028440d7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: PR 1900, teste do selo e da entrega com o Python isolado (v049 E1.4265)

Diff revisado (`cdbcebd4d5a2..88a1b94ced`): `tests/test_selo_e_entrega.py` e `changelog.d/v049-teste-selo-isolado.md`. Nenhum código de produção, hook, configuração ou CI mudou.

- ci: 88a1b94cedb24b7729acad56ac35d3b4028440d7 verde

`gh pr checks 1900`: todos concluídos e verdes (dois pulados são de push na develop ou informativos), fora `bateria (espera parecer)`, que aguarda o parecer.

afrouxamento real: não. O `-I` só tira do processo filho a entrada de quem roda o teste (variáveis `PYTHON*`, pasta corrente, site do usuário). Nenhuma asserção, limite, hook ou passo de CI saiu ou mudou, e um teste entrou. Efeito lateral, sem peso de controle: sob `-I` a pasta do script também fica fora do `sys.path`, então este módulo não veria um arquivo de `bin/` que sombreasse um módulo da biblioteca padrão.

## Achados

- A1 (recomendado) tests/test_selo_e_entrega.py:174 · A falha não traz o caminho do módulo carregado: a mensagem é fixa. No caso da pasta corrente o rótulo é só PYTHONPATH=':' e a pasta não aparece. Incluir `__file__` no texto do SystemExit resolve.
- A2 (recomendado) changelog.d/v049-teste-selo-isolado.md:2 · A frase promete mais que o diff: os filhos que o forge-check abre sem -I (bin/forge-check:7477 e :13448, visto por leitura) herdam o PYTHONPATH de quem roda. O PR declara o limite; o fragmento não.
- A3 (recomendado) tests/test_selo_e_entrega.py:632 · O -I de Hook.lancar não tem teste que fique vermelho sem ele (o PR declara).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: módulo alheio em pasta do `PYTHONPATH` não entra no forge-check | CT-01 | entrada explícita | passou; vermelho sem o `-I` |
| CA-2: módulo alheio na pasta corrente não entra | CT-02 | entrada vazia do `PYTHONPATH` | passou; vermelho sem o `-I` |
| CA-3: a falha diz de onde veio o módulo errado | CT-03 | `n/a` | atendido em parte (A1) |

## Cenários e resultado real

CT-01 e CT-02 são os dois `subTest` de `PythonDeQuemRoda.test_rodar_ignora_o_python_de_quem_roda`. Só essa classe rodou aqui (o módulo inteiro e a suíte são os do CI).

Verde no head, em cópia própria:

```
$ python3 -m unittest tests.test_selo_e_entrega.PythonDeQuemRoda -v
Ran 1 test in 2.795s
OK
```

Vermelho sem a mudança: o `forge-testes --vermelho` não serve aqui, porque a correção está no próprio arquivo de teste. Rodei o mesmo comando numa extração do head (`git archive`) no scratchpad, com o `-I` retirado só de `Repositorio.rodar`:

```
FAIL: ... (PYTHONPATH='<scratchpad>/v049-e14265/tmp/forge-selo-udcbnedl/alheia')
AssertionError: 1 != 0 : json.py de quem roda
FAIL: ... (PYTHONPATH=':')
AssertionError: 1 != 0 : json.py de quem roda
Ran 1 test in 1.593s
FAILED (failures=2)
```

CT-03: a saída diz que o módulo é o `json.py` de quem roda e o rótulo do `subTest` separa os dois casos. No primeiro, o rótulo traz a pasta; no segundo, só `':'`, que a docstring explica como pasta corrente.

## Não verificado
- Efeito dos filhos do forge-check sem `-I` (A2): só leitura, sem rodada.
- `-I` de `Hook.lancar` (A3): a classe `Hook` não rodou aqui; vale o CI verde.
- Mutantes: nenhuma linha de guarda de produção mudou; `mutação (specs do diff)` verde no CI.
