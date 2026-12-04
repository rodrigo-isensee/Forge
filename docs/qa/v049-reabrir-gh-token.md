---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-reabrir-gh-token
commit: 37e2a75d4f354f5a6f8d8619ec86644a009e2dbb
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (E1.292, entrega do E1.286)

Mudança só de texto (README, `templates/projeto/CLAUDE.md`, `scripts/jarvis-forge`, `scripts/preparar-estacao.sh`, `skills/falar-com-o-dono/nao-trava.md`). Sem PR: o CI da suíte inteira fica para o PR, e este parecer não afirma CI verde.

- suíte: 37e2a75d4f354f5a6f8d8619ec86644a009e2dbb rc=0 módulos=test_jarvis_nucleo,test_orcamento_instrucao

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhuma orientação de reabrir com o texto antigo | CT-01 `git grep` por "reabr*" perto de jarvis/sessão, fora de histórico e pareceres | n/a | passou: README.md:37 e templates/projeto/CLAUDE.md:11 trazem o export; o resto é contexto sem ligação com a orientação |
| Avisos do `scripts/jarvis-forge` imprimem o comando literal sem rodar o gh | CT-02 leitura das linhas 135, 147, 154 | o `$(gh auth token)` escapado dentro de `echo` entre aspas duplas | passou |
| Testes de texto afetados | CT-03 `python3 -m unittest tests.test_jarvis_nucleo` | n/a | passou: 47 testes, OK |
| idem | CT-04 `python3 -m unittest tests.test_orcamento_instrucao` | n/a | passou: 11 testes, OK |

## Cenários e resultado real
- CT-02: nas três mensagens o `$(gh auth token)` vai escapado, então sai como texto e o gh não roda ao avisar.
- CT-03 e CT-04 rodados um por vez, só os módulos afetados, sem suíte nem mutação (ordem do dono). Sem `-I`, porque o módulo `tests` depende do diretório atual.
- Vermelho antes do verde e mutação: não se aplicam, pois não há teste novo nem regra de código no diff.
