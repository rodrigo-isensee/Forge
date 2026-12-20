---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-vigiar-ci-paginar
commit: 057e27a93ec8a529ec29a6441be92c18f5f9067f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049-vigiar-ci-paginar (E1.3129)

- ci: 057e27a93ec8a529ec29a6441be92c18f5f9067f verde via 6e0e234c1c7108f64b56781ed0cedc005b2893c8
O descendente 6e0e234c difere do `commit:` só em `docs/reviews/v049-vigiar-ci-paginar.md` (G3.7). `gh pr checks 1625` no 6e0e234c: tudo verde (suíte 1 a 10, passos, pareceres, python 3.14, instalação, teto de pulados, mutação das specs do diff, catraca (conferência)); pendente só `bateria (espera parecer)`, que espera este parecer.

## Escopo
Diff da entrega (4 arquivos): `bin/forge-vigiar-ci` (`gh_api(..., paginar)`, `juntar_paginas`, ruleset lido com `--paginate`), `tests/test_vigiar_ci.py`, `tests/mutantes/v049-vigiar-ci-paginar.json`, fragmento de changelog. Contrato: o ruleset da base lido em todas as páginas; a proteção clássica (objeto) segue sem paginar.

## Afrouxamento
Não há. O diff não remove nem relaxa guarda, teste, invariante ou regra: a leitura passa a juntar todas as páginas (antes, só a 1.ª), e fluxo vazio, quebrado, com lixo ou com página que não é lista continua dando "regras não lidas" (erro 2). Os testes só ganham casos.

## Critério → teste → resultado
| Critério (E1.3122) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Exigido só na 2.ª página do ruleset segura a espera | `test_exigido_so_na_2a_pagina_do_ruleset_segura_a_espera` | página vazia no meio; 3 leituras do PR | passou |
| Fluxo vazio, só espaços, quebrado, lixo depois, página objeto, só objeto: erro 2 | `test_pagina_do_ruleset_quebrada_ou_fora_da_forma_sai_erro_2` | vazio; fim do fluxo; forma | passou |
| Proteção clássica (objeto) não passa pela junção | `test_exige_soma_aos_do_ruleset` | objeto único | passou |
| Chamada com `--paginate` só no ruleset | gh falso casa o comando inteiro (`REGRAS`) | comando exato | passou |

## Cenários e resultado real
- `python3 -m unittest tests.test_vigiar_ci` na cópia do QA (head 6e0e234c, igual ao 057e27a9 fora de docs/reviews/): `Ran 45 tests in 6.749s · OK`.
- Mutantes: a rodada local de `tests/mutantes/v049-vigiar-ci-paginar.json` não rodou: "o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75" (nada executado). Vale o check do CI `mutação (specs do diff) (tests/mutantes/v049-vigiar-ci-paginar.json)`: pass, no head 6e0e234c.
- `bin/forge-mutante --cobertura --base 095fd86034d71a413cccbf2ad712a18c3e9e7723`: as condições mudadas (linhas 79, 85, 94, 97, 99) saem "coberta" por M6, M7, M5, M3, M4; M1 e M2 cobrem o return e a chamada. Nenhuma condição sem mutante.
- Vermelho antes do verde: não rodei `forge-testes --vermelho` (máquina carregada, trava da suíte indisponível). Lacuna declarada, não bloqueante: os mutantes M1 a M7 mortos no CI fazem os mesmos testes caírem sob o desenho antigo.
- Janela de carga: load1/nproc 1.00 na tentativa dos mutantes; o único módulo rodado levou 7 s.
- Acessibilidade e E2E de navegador: n/a (ferramenta de linha de comando).
