---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-reabrir-gh-token
commit: 8d5642e7dc2cbe3474ee0bd6232414be3365743a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (E1.292, entrega do E1.286)

Mudança só de texto (README, `templates/projeto/CLAUDE.md`, `scripts/jarvis-forge`, `scripts/preparar-estacao.sh`, `skills/falar-com-o-dono/nao-trava.md`). O PR 1203 existe agora: o CI da suíte inteira é o da linha `ci:` abaixo (no 8d5642e7 não houve run; o descendente 5cc0f0b3 só muda docs/qa/ e docs/reviews/, e o run dele concluiu verde, fora os jobs de push na develop, pulados por desenho).

- suíte: 8d5642e7dc2cbe3474ee0bd6232414be3365743a rc=0 módulos=test_jarvis_nucleo,test_orcamento_instrucao
- ci: 8d5642e7dc2cbe3474ee0bd6232414be3365743a verde via 5cc0f0b3905b42c7616d8a805cf3891c05bc45ae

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

## Revalidação do delta (37e2a75d..8d5642e7)
`forge-check parecer delta` lista README.md, scripts/preparar-estacao.sh, skills/falar-com-o-dono/nao-trava.md e templates/projeto/CLAUDE.md: cada um ganhou só a frase "o gh deve estar logado na conta do bot, papel Write e sem Admin, ADR 0009" junto do export do GH_TOKEN, sem mudar lógica. `bash -n scripts/preparar-estacao.sh`: ok. `git grep 'gh auth token'` fora de histórico e pareceres: toda orientação de reabrir traz a frase; o resto são os `echo` do jarvis-forge (atualização, sem relação) e código do ci-local.
- CT-03 de novo: `tests.test_jarvis_nucleo`, 47 testes, OK.
- CT-04 de novo: `tests.test_orcamento_instrucao`, 11 testes, OK.
- Sem PR: CI da suíte inteira não afirmado. Sem teste novo nem regra de código: vermelho e mutação não se aplicam.
