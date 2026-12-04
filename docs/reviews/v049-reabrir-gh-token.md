---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-reabrir-gh-token
commit: 37e2a75d4f354f5a6f8d8619ec86644a009e2dbb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.290, código do E1.286, cartão REABRIR-COM-GH-TOKEN)

## Achados
- A1 (recomendado) bin/forge-doutor:181 · "feche e abra a sessão" e bin/forge-upgrade:127 "reabra o Claude" orientam reabrir sem citar o export do GH_TOKEN; fora do cartão (não nomeiam o comando de abertura), vale cartão para alinhar depois do merge.

## Parecer
Aprovado. Diff `b37f63f1..37e2a75d`: 8 linhas em 5 arquivos (README.md 2, scripts/jarvis-forge 3, scripts/preparar-estacao.sh 1, skills/falar-com-o-dono/nao-trava.md 1, templates/projeto/CLAUDE.md 1) e o fragmento `changelog.d/v049-reabrir-gh-token.md`.

- Escopo: só a orientação de reabrir muda; nos scripts, só o texto de `echo`/heredoc, sem lógica. O escape em `scripts/jarvis-forge` (`\"\$(gh auth token)\"` dentro de aspas duplas) imprime o comando literal, sem executar `gh`.
- Texto antigo: busca `reabr(ir|a) a sess` em agents, skills, scripts, templates e README acha só as 6 linhas já com o export; os demais `reabr` são de outro assunto (A1 é o único vizinho).
- R-NEUTRO: os textos para projetos (template e nao-trava.md) citam só `gh`, `GH_TOKEN`, `jarvis` e `jarvis-forge`, ferramentas da própria fábrica; nada de projeto.
- `## Sem teste` do corpo: as duas justificativas (scripts/jarvis-forge e scripts/preparar-estacao.sh, só texto) procedem; nenhum teste prende a frase antiga (grep em tests/ vazio) e `bash -n` passa nos dois.
- Testes afetados, um módulo por vez: `tests.test_jarvis_nucleo` 47 OK; `tests.test_orcamento_instrucao` 11 OK. Sem guarda mudada, sem mutante a declarar.
- Sem PR ainda: a suíte inteira fica para o CI do PR; este parecer não afirma CI verde.

- suíte: 37e2a75d4f354f5a6f8d8619ec86644a009e2dbb rc=0 módulos=test_jarvis_nucleo,test_orcamento_instrucao
