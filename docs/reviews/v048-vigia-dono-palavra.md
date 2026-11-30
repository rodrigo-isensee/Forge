---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-dono-palavra
commit: d6905e91d357a88b3b401dafbcdccd48d8d95a1c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.658, PR 1042, VIGIA-DEPENDE-DONO-PALAVRA)

1ª rodada, delta de 89c8f592 até d6905e91 (um commit de código, E14.592). Não havia parecer de review anterior deste item, então não há bloqueante antigo a conferir.

- ci: d6905e91d357a88b3b401dafbcdccd48d8d95a1c verde

## O que foi lido
- `hooks/vigia.py:635-641`: `depende_do_dono` passa a usar `_MARCA_DE_DEPENDENCIA = _varredura(MARCAS_DE_DEPENDENCIA)`, o mesmo casamento de `prs_dispensados` (palavra inteira e marca negada engolida). O nome é resolvido na hora da chamada, então declará-lo depois da função funciona. São 3 linhas de código, abaixo do teto do H1.
- `tests/test_vigia.py:197-217`: três testes de comportamento (pedaço de palavra, marca negada, marca inteira depois de uma negada), sem ler o texto da fonte.
- `tests/mutantes/v048-vigia-dono-palavra.json`: a guarda mudada (`hooks/vigia.py:638`) tem dois mutantes, um para o ramo da negação e outro que volta ao casamento por substring. A spec antiga de time parado foi alinhada ao novo texto da linha.
- O item do Entregar (E14.592) tem um commit que o cobre, e o fragmento de `changelog.d/` está presente.

## Ferramentas (citadas, não refeitas)
- CI do `Revisar-sha`: todos os checks verdes, incluindo `instalação (python 3.14)`, `bateria (verificações longas)`, `teto de pulados`, `bateria (python 3.14)` e as 5 partes da suíte.
- Mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v048-vigia-dono-palavra.json` deu os dois mutantes da guarda de `hooks/vigia.py:638` como mortos. O mutante de time parado alinhado (`--ids` da spec `v0480-vigia-time-parado.json`) também morreu. `--cobertura --base 89c8f592` deu `coberta · hooks/vigia.py:638`.
- Testes do arquivo mudado: `python3 -m unittest tests.test_vigia tests.test_vigia_parado` com 45 testes, OK.

## Achados
- A1 (recomendado) hooks/vigia.py:544 · Com a palavra inteira, flexões deixam de contar ("depois dos", "esperando", "bloqueada"). No KANBAN real, 2 cartões de Pronto para fazer com Obs. "depois dos 7" passam a livres e o vigia avisa de time parado. Sugestão: pôr as flexões nas marcas. O teste de :205 fixa "depois dos" como não-marca.

## Sondas

## Parecer
Aprovado. A mudança faz o que o cartão pede: o cartão livre usa o mesmo casamento dos PRs dispensados, com teste de comportamento para cada ramo e um mutante morto por guarda mudada. O A1 não bloqueia, porque o requisito pedia justamente a palavra inteira e o efeito é um aviso a mais, não um silêncio. Ele vira cartão depois do merge: decidir se "depois dos" e as outras flexões são marcas de dependência. A medida foi um script que comparou o casamento antigo com o novo nas linhas de Pronto para fazer do KANBAN e mudou o resultado de 2 cartões.
