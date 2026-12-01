---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-so-quando-afrouxa
commit: 9ae86dd17f484e215ad04fbf33de0bb6466180ca
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (#1101, CATRACA-ROTULO-SO-AFROUXA, revalidação da volta 1, E14.1100)

Delta lido (H3): `forge-check parecer delta docs/reviews/v048-catraca-so-quando-afrouxa.md`, intervalo `3b2086bf..9ae86dd1`, no domínio: `tests/catraca.py`, `tests/test_catraca_so_quando_afrouxa.py`, `tests/mutantes/v048-catraca-so-quando-afrouxa-3.json`, `tests/mutantes/v048-catraca-so-quando-afrouxa-5.json` (nova) e o fragmento do changelog. Nada fora do delta foi relido.

- ci: 9ae86dd17f484e215ad04fbf33de0bb6466180ca verde

Rodado à mão: `tests.test_catraca_so_quando_afrouxa` (26 testes, OK) e `bin/forge-mutante` nas listas `-3` e `-5` (6 de 6 e 6 de 6 mortos, rc=0).

## Conferência dos achados da 1ª rodada
- A1 (resolvido): `origem_do_parecer` (tests/catraca.py:1419) percorre o 1.º pai a partir do head e aceita o status mais novo da conta aceita enquanto o diff `c..head` fica só em `PARECERES`; o primeiro commit com outro arquivo encerra a busca. `conferir` recebe `headRefOid` = origem e o registro usa a origem. A sonda S1 virou `test_a12_parecer_commitado_depois_do_status_mantem_a_dispensa` (e o status reprovado mais novo derruba); `test_a6` prova que commit em `docs/notas.md` depois do status pede o rótulo. Mutantes CSA30 a CSA32 mortos. Sem status ou com `rev-list` vazio, o `max([])` levanta e o chamador pede o rótulo (falha fechada).
- A3 (resolvido): DINAMICOS soma leitura (`open`, `read_text`, `load`), processo (`run`, `Popen`, `system`, `exec*`, `spawn*`) e reflexão (`getattr`, `globals`, `vars`, `__dict__`); `test_a9_guarda_lida_rodada_ou_por_reflexao_pede_o_rotulo` cobre as sondas S1 a S3 da segurança e as do QA com a base já importando `subprocess`, `json` e `Path`. Mutantes CSA33 a CSA35 mortos.
- A2 (recomendado, sem mudança neste delta): segue para cartão do devops-engineer depois do merge.

## Achados
- A4 (recomendado) tests/catraca.py:1358 · a lista de processo e reflexão ainda deixa passar `os.posix_spawn`/`posix_spawnp` (o hook já importa `os`) e `f.__globals__["__builtins__"]` (subscrito, não nome): `_usos` devolve vazio para os dois (sonda local); cartão para a segurança decidir se a cerca A9 os inclui.

## Parecer
Aprovado. A1 resolvido como sugerido (herança pelo domínio do G3.7, como o `vigentes`), com teste do caso que mantém e do que derruba; A3 resolvido com caso de abuso por classe. A4 é defesa em profundidade numa lista de negação que só pesa com um parecer de segurança `afrouxa: não` errado; vira cartão depois do merge.
