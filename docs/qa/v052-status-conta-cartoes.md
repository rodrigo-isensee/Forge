---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-status-conta-cartoes
commit: 71429d0dbf31ff59dfea6ead1f538cc4942e8bba
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-30
---
# QA: a linha da versão no status conta cartões entregues (PR 2019)

A linha `contador da versão` do `forge-check status` sai igual à do `forge-contador --quadro` no quadro real e em projeto com `docs/pedidos/`. Fora desse caso há um defeito médio (A1): o quadro contado pode ser o de outro lugar.

- ci: 71429d0dbf31ff59dfea6ead1f538cc4942e8bba verde

Lido por `gh pr checks 2019`: todos passam, menos o que espera o parecer; os demais pulados são de push na develop.

afrouxamento real: não. A linha é informativa; nenhum hook, portão ou corte de versão lê o número do status (o recibo e o corte chamam o `forge-contador` direto). Sem o arquivo do quadro, a conta é a de antes.

## Achados
- A1 (recomendado) bin/forge_estado.py:206 · projeto sem docs/pedidos/, com ~/.forge-contrib/docs/pedidos/ e KANBAN.md ali: o status conta o quadro de lá, não o do projeto. Sonda: 7 de 20; o contador com o quadro do projeto diz 3 de 20.

## A1: severidade, passos e conserto
- Severidade: média. Número errado numa linha informativa, com contorno simples (criar `docs/pedidos/`, que o modelo de projeto já traz).
- Não bloqueia: exige projeto sem `docs/pedidos/` numa máquina com essa pasta de outro; a escolha da raiz já valia para a linha das decisões abertas; o autor declarou o caso no PR.
- Passos: projeto com `KANBAN.md` próprio (3 cartões em Pronto) e sem `docs/pedidos/`; `HOME` com `.forge-contrib/docs/pedidos/` e `.forge-contrib/KANBAN.md` (7 cartões); rodar `forge-check status --raiz <projeto>`.
- Esperado: `0.1.2: 3 de 20`, o de `forge-contador --raiz <projeto> --quadro <projeto>/KANBAN.md`.
- Obtido no head: `0.1.2: 7 de 20 (develop local, sem origin)`. Na base: `1 de 20` (PRs do próprio projeto).
- Sem `KANBAN.md` no projeto, o mesmo arranjo também dá `7 de 20`.
- Dono do conserto: autor da branch ou `tech-lead`, em cartão.
- Teste de negócio: não. O conserto só faz cumprir a ordem já dada (o número do contador com o quadro do projeto).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Status e contador dizem o mesmo número, com quadro | `test_com_quadro_o_numero_e_o_do_contador_que_conta_cartoes`; sonda; quadro real | cartão anterior à marca não conta | passou |
| Sem quadro, a linha segue a de antes | `test_sem_quadro_a_linha_e_a_de_antes`; sonda | arquivo ausente | passou |
| Quadro vazio ou ilegível não derruba o status | sonda | vazio, não UTF-8 | passou |
| Projeto sem `docs/pedidos/`: o quadro contado é o do projeto | sonda | pasta ausente | falhou com `.forge-contrib` de outro (A1); passou sem ela |

## Cenários e resultado real
Sonda em projetos de mentira no TMPDIR, com `HOME` próprio e `gh` falso; base `6cfa03ff01fe` contra o head.

| Cenário | Base | Head | `forge-contador --quadro` do projeto |
|---|---|---|---|
| Quadro com 2 cartões | 1 de 20 | 2 de 20 | 2 de 20 |
| Sem quadro | 1 de 20 | 1 de 20 | n/a |
| Quadro vazio | 1 de 20 | 0 de 20 | 0 de 20 |
| Quadro sem a coluna Pronto | 1 de 20 | 0 de 20 | 0 de 20 |
| Quadro não UTF-8 | 1 de 20 | não verificável (não é UTF-8), rc 0 | rc 2 |
| `KANBAN.md` é pasta | 1 de 20 | 1 de 20 | rc 2 |
| `KANBAN.md` é link quebrado | 1 de 20 | 1 de 20 | rc 2 |
| Sem `docs/pedidos/`, quadro próprio (3), sem `.forge-contrib` | 1 de 20 | 3 de 20 | 3 de 20 |
| Sem `docs/pedidos/`, sem quadro, `.forge-contrib` de outro (7) | 1 de 20 | 7 de 20 | n/a |
| Sem `docs/pedidos/`, quadro próprio (3), `.forge-contrib` de outro (7) | 1 de 20 | 7 de 20 | 3 de 20 |

Pasta ou link quebrado no lugar do quadro contam como "sem o arquivo", como diz o fragmento; não abrem achado.

Quadro real, só leitura, `develop` do origin em `6cfa03ff01fe`: status `0.51.4: 2 de 20` e contador `0.51.4: 2 de 20`. O contador avisa no stderr que 15 cartões ficaram fora por falta de data; o status não mostra o aviso (declarado no PR). O status inteiro levou 3,4 s, abaixo do prazo de 8 s do hook de estado.

## Vermelho antes do verde e mutação
- A sonda reproduz o arranjo do teste novo: a base dá 1 de 20 onde ele exige 2 de 20; o head dá 2 de 20. `forge-testes --vermelho` não rodou: o brief limita o teste local a um módulo.
- `python3 -m unittest tests.test_forge_status_estado`: `Ran 26 tests in 4.206s`, `OK`.
- `forge-mutante --cobertura --base 6cfa03ff01fefebadf907e0fa4762364c83f52ce`: `coberta · bin/forge_estado.py:208` pela spec `tests/mutantes/v052-status-conta-cartoes.json`, `rc=0`.
- A rodada dos mutantes não foi local; vale o check `mutação (specs do diff)` do CI no head, que passou.

## Não verificado
- Acessibilidade: não há interface.
- O registro do defeito em `docs/qa/bugs/` não foi criado: o commit desta rodada é só o parecer.
