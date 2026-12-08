---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-constituicao-mock
commit: c5ada76e358cc3ec9a541516f59188264002ee18
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.943, PR 1317, cartão J1)

Escopo revisado: `git diff 436483d2..c5ada76e` (4 arquivos, 86 linhas, sem código de controle: 1 linha no modelo, 2 linhas no mapa, teste de texto e fragmento).

## CI
- ci: c5ada76e358cc3ec9a541516f59188264002ee18 verde

Run 47958624996 (`headSha` c5ada76e): suíte 1..10/10, instalação, verificações longas, passos, teto de pulados e catraca (conferência) verdes; `bateria (espera parecer)` pendente por esperar este parecer.

## Conferências do brief
- Faz o que o cartão pede: `templates/projeto/docs/constituicao.md:13`, em `## Portões de qualidade`, exige no contrato mudado o mock do consumidor atualizado e o E2E de aceite rodando contra ele, cita `R-QA` e a skill `qa-testing` pelo nome, sem copiar frase da regra.
- `R-QA` intacto: o diff não toca `docs/regras/`; o item só acrescenta um portão do projeto, não muda nem afrouxa a regra. O teste `test_ataque2` confere que nenhum trecho de 40+ caracteres de `R-QA` aparece na seção.
- Neutralidade (`R-NEUTRO`): sem ferramenta, framework nem nome de projeto no item; `test_ataque4` guarda isso.
- Mapa só acrescenta: `bin/forge-testes:270` e `:286` entram antes dos padrões largos `(migrations|templates)/.*` e `(agents|skills|docs)/.*`, com o mesmo destino deles mais o módulo novo (superconjunto, primeira casa vence em `planejar`); nenhuma entrada anterior casa esses dois caminhos, então nada fica sombreado. `forge-testes --listar templates/projeto/docs/constituicao.md docs/regras/R-QA.md` inclui `test_constituicao_mock_contrato`.
- Sem guarda nova: nenhuma linha `if`/`die`/`exit`/`raise` de controle mudada; sem mutante declarado, como o brief prevê.
- Commits: três, Conventional Commits em português, teste antes do texto.

## Testes rodados (só o delta, um por vez, `FORGE_SUITE_PROCS=1`)
- `python3 -m unittest tests.test_constituicao_mock_contrato`: 6 testes, OK.
- `python3 -m unittest tests.test_forge_testes`: 21 testes, OK.
- Mutante à mão 1 (item removido do modelo): o módulo novo falha (2 falhas, 1 erro). Mutante 2 (item sem `` `R-QA` ``): falha (1). Árvore restaurada, `git status` limpo.

## Parecer
Aprovado no head c5ada76e. Mudança pequena e coerente com o cartão: o modelo ganha o portão sem copiar a regra, o teste ataca seção, citação, ordem, neutralidade e cópia, e o mapa leva o teste quando a constituição ou o `R-QA` mudam.
