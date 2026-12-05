---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-reabrir-gh-token
commit: 8d5642e7dc2cbe3474ee0bd6232414be3365743a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.290 e revalidação E1.324, código do E1.286, cartão REABRIR-COM-GH-TOKEN, PR 1203)

## Achados
- A1 (recomendado) bin/forge-doutor:181 · "feche e abra a sessão" e bin/forge-upgrade:127 "reabra o Claude" orientam reabrir sem citar o export do GH_TOKEN; fora do cartão (não nomeiam o comando de abertura), vale cartão para alinhar depois do merge.

## Parecer
Aprovado no 8d5642e7 (rodada 2, E1.324). O A1 da rodada 1 segue recomendado, para cartão depois do merge.

### Rodada 2 (E1.324, delta 37e2a75d..8d5642e7)
Delta lido: `forge-check parecer delta docs/reviews/v049-reabrir-gh-token.md` deu "revalida: sim (scripts/preparar-estacao.sh mudou depois do parecer)"; li só `37e2a75d..8d5642e7` (commit 8d5642e7, volta do A1 da segurança pela decisão do dono de 04/12 19:02, "mantém com o aviso").

- Escopo: 5 linhas de texto em README.md (2: sessão automática e "Vários projetos"), scripts/preparar-estacao.sh (1, só o heredoc com delimitador entre aspas, sem expansão nem lógica), skills/falar-com-o-dono/nao-trava.md (1) e templates/projeto/CLAUDE.md (1). O export do GH_TOKEN fica; a frase só soma o aviso.
- Coerência: as 5 ocorrências dizem o mesmo (gh logado na conta do bot, papel Write e sem Admin, ADR 0009), variando só a redação ("deve estar logado" / "com o gh logado"); bate com a ADR 0009 (GH_TOKEN dos agentes pela conta do bot, papel Write e sem Admin, cartão TOKEN-AGENTES-BOT).
- R-NEUTRO: nada de projeto; o modelo cita só gh, a conta do bot e a ADR da fábrica.
- Sem guarda mudada, sem mutante a declarar; `bash -n scripts/preparar-estacao.sh` rc=0.
- Testes afetados, um módulo por vez (FORGE_SUITE_PROCS=1): `tests.test_sessao_automatica` 22 OK; `tests.test_guia_varios_projetos` 5 OK; `tests.test_orcamento_instrucao` 11 OK; `tests.test_jarvis_nucleo` 47 OK.
- CI: sem run no 8d5642e7 (enviado antes do PR 1203); o run do descendente 474855e7 (diff `8d5642e7..474855e7` só em docs/qa/) está verde em todos os checks fora `bateria (espera parecer)`, que espera este parecer (G3.7: verde pelo run do descendente 474855e71e34c62cfbe7ae05e08b01ab1d0219c0).

### Rodada 1 (E1.290, código 37e2a75d)
Diff `b37f63f1..37e2a75d`: 8 linhas em 5 arquivos (README.md 2, scripts/jarvis-forge 3, scripts/preparar-estacao.sh 1, skills/falar-com-o-dono/nao-trava.md 1, templates/projeto/CLAUDE.md 1) e o fragmento `changelog.d/v049-reabrir-gh-token.md`.

- Escopo: só a orientação de reabrir muda; nos scripts, só o texto de `echo`/heredoc, sem lógica. O escape em `scripts/jarvis-forge` (`\"\$(gh auth token)\"` dentro de aspas duplas) imprime o comando literal, sem executar `gh`.
- Texto antigo: busca `reabr(ir|a) a sess` em agents, skills, scripts, templates e README acha só as 6 linhas já com o export; os demais `reabr` são de outro assunto (A1 é o único vizinho).
- R-NEUTRO: os textos para projetos (template e nao-trava.md) citam só `gh`, `GH_TOKEN`, `jarvis` e `jarvis-forge`, ferramentas da própria fábrica; nada de projeto.
- `## Sem teste` do corpo: as duas justificativas (scripts/jarvis-forge e scripts/preparar-estacao.sh, só texto) procedem; nenhum teste prende a frase antiga (grep em tests/ vazio) e `bash -n` passa nos dois.
- Testes afetados: `tests.test_jarvis_nucleo` 47 OK; `tests.test_orcamento_instrucao` 11 OK (37e2a75d).

- ci: 8d5642e7dc2cbe3474ee0bd6232414be3365743a verde
- suíte: 8d5642e7dc2cbe3474ee0bd6232414be3365743a rc=0 módulos=test_sessao_automatica,test_guia_varios_projetos,test_orcamento_instrucao,test_jarvis_nucleo
