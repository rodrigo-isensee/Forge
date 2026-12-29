---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-load-module-c
commit: f1d054bbed4dced5379b2a9cc54f0eb8a16cd453
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, 12 módulos de teste do forge-copia sem o load_module() (PR 1971, E900.857)

## Sondas

## Parecer
Aprovado, sem achado. O PR troca a forma de carga em 12 módulos de teste e não toca código de produção; o que os testes provam segue igual.

**As cargas.** Comparei por script a base e o head: 28 usos antes e 28 depois, com o mesmo nome de módulo e o mesmo arquivo, na mesma ordem. Desfeita a troca, só diferem as linhas de importação, a que põe `tests/` no caminho e as duas chamadas que passam a levar a `CARGA` na frente do programa. O apoio `tests/apoio_carregar.py`, o `tests/proc_legivel.py`, as specs de `tests/mutantes/` e o `tests/config.json` não mudaram. A paridade do apoio com a forma antiga foi conferida no parecer do PR 1965 e não a refiz.

**Programas em outro processo.** São seis usos, todos com `-I`. Três já recebiam a pasta pela `CARGA` de `proc_legivel`; os outros três (um em `tests/test_forge_copia_base.py`, dois em `tests/test_forge_copia_deps.py`) passam a pô-la. O caminho acrescentado é só o de `tests/`, absoluto. Nenhum dos 577 nomes dessa pasta coincide com módulo da biblioteca padrão (lista do Python 3.14.4) nem com nome de `bin/`, e o `forge-copia` põe a pasta `bin/` dele na frente ao carregar.

**Testes e asserções.** Pela árvore de sintaxe, a lista de testes de cada um dos 12 módulos é a mesma, na mesma ordem, e as chamadas de asserção, falha e pulo são as mesmas.

**Tamanho.** 97 linhas mudadas ao todo, um comportamento só.

- afrouxamento real: não

O motivo: nenhum teste, asserção, guarda, spec ou configuração saiu ou ficou mais fraco, e o isolamento do `-I` segue nos seis programas, com uma pasta do próprio repositório a mais em três deles.

- ci: f1d054bbed4dced5379b2a9cc54f0eb8a16cd453 verde

Pendente no PR só o check que espera o parecer. Rodado aqui: `tests/test_apoio_carregar.py`, `tests/test_forge_copia_base.py` e `tests/test_forge_copia_deps.py`, 261 testes, OK. Os outros dez módulos, a suíte inteira e a mutação são os do CI; não li o log dele.
