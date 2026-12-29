---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-load-module-a
commit: ae2865a930c5b423f4611837ead3a1790c5e0e8a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, 19 módulos de teste sem o load_module() (PR 1965, E900.820)

## Sondas

## Parecer
Aprovado, sem achado. O PR troca 20 cargas em 19 módulos de teste pelo `carregar` de `tests/apoio_carregar.py`, com o mesmo resultado, e não toca código de produção.

**Paridade com o `load_module()`.** Li o fonte do carregador no Python 3.14.4 (`_load_module_shim`, `_exec`, `_init_module_attrs`) e rodei os dois lado a lado em 12 cenários, comparando atributos, identidade do objeto, registro e exceção. Onze deram igual:
- módulo novo, com e sem docstring;
- nome já registrado: reexecuta no mesmo objeto, com `__file__`, `__spec__` e `__loader__` do arquivo novo, e guarda os nomes da execução anterior;
- falha no meio (exceção, sintaxe, `SystemExit`): o módulo novo sai do registro, o que já estava fica;
- módulo que se troca ou se apaga em `sys.modules` durante a execução.

A única diferença: ao reexecutar um arquivo sem docstring sobre um módulo que tinha uma, o `load_module()` deixava o `__doc__` antigo e o `carregar` o deixa em `None`. Exige recarregar o mesmo nome a partir de outro arquivo; nos 19 módulos cada nome serve a um arquivo só. Por leitura, o `carregar` também não toma a trava de importação por nome, o que só importaria com cargas do mesmo nome em threads.

**Asserções e testes.** Comparei a árvore de sintaxe dos 19 módulos entre a base e o head: 438 testes e 961 chamadas de asserção, falha ou pulo, idênticas e na mesma ordem. O subprocesso de `tests/test_teto_do_registro.py` roda na raiz do repositório, então o caminho relativo `tests` que ele acrescenta resolve.

**O commit refeito.** O reflog da cópia do autor mostra o wip e dois `--amend`, todos sobre a mesma base. Do wip ao head só entraram quatro arquivos novos (apoio, teste dele, spec e fragmento), todos no diff do PR; nada saiu, e a cópia está limpa.

**Tamanho.** 172 linhas mudadas ao todo, 150 sem as 22 da spec de mutantes: dentro do teto. Segue um comportamento só, a forma de carregar a ferramenta nos testes.

**Mutantes.** A spec cobre os dois lados da guarda `if modulo is novo` de `tests/apoio_carregar.py`. Não os rodei: a prova é o job de mutação do CI, verde no head; não li o log dele.

- afrouxamento real: não

O motivo: nenhum teste, asserção, guarda ou configuração saiu ou ficou mais fraco. A lista de nomes que carregam código em `tests/catraca.py` cita o carregador trocado, mas vale só para os arquivos da dispensa do dia a dia, que este PR não toca.

- ci: ae2865a930c5b423f4611837ead3a1790c5e0e8a verde

Rodado aqui, só o teste novo: `python3 -m unittest tests.test_apoio_carregar`, 5 testes, rc=0. A suíte inteira é a do CI.
