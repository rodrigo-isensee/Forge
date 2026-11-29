---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-conferente-git-a-e-atual
commit: ce09e6baf0775ea0ca475bd2894301a48538cfe9
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 CONFERENTE-GIT-A-E-ATUAL (E14.122, volta 1, delta 16c1f2b2..ce09e6ba)

- ci: ce09e6baf0775ea0ca475bd2894301a48538cfe9 verde

Delta lido: `agents/conferente.md` (linha 21 encurtada) e `tests/test_conferente_estavel.py` (COMANDOS_SHA); `hooks/conformidade.py` não mudou. A1 e A2 da rodada 1 estão resolvidos.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: instrução abaixo do teto 6936, sem subir o teto | test_orcamento_instrucao | teto de caracteres | passou local e na suíte 1/5 do CI |
| A2: hash da seção de comandos atualizado (cita E14.115) | test_conferente_estavel.test_secao_identica | hash da seção | passou local e na suíte 4/5 do CI |
| Linha encurtada ainda diz o que o hook aceita | leitura contra test_guarda_conferente | `--list` e `--contains` sem o "com padrão" e o "<commit>" | passou (texto: sem argumento, `--list`, `-r`, `-a`, `--contains`, juntos; `--show-current` só) |

## Cenários e resultado real
- Local: `python3 -m unittest tests.test_orcamento_instrucao tests.test_conferente_estavel tests.test_guarda_conferente`: 43 testes, OK.
- CI do head: suítes 1/5 a 5/5, instalação, bateria (passos), verificações longas e python 3.14 passaram; `bateria` e `bateria (pareceres)` esperam pareceres (exceção do brief).
- Delta sem regra de código nova: vermelho e mutantes da rodada 1 seguem valendo (o hook não mudou).
