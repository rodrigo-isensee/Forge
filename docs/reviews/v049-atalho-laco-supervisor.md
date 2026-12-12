---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atalho-laco-supervisor
commit: ff0b3a560642e40d84321be65f1063b7fb28dba5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1633, PR 1416, BP3 S1 laço supervisor do atalho), rodada 2

- ci: ff0b3a560642e40d84321be65f1063b7fb28dba5 verde

Revalidação do parecer reprovado 59e35c1c (head 519becb3) sobre a volta 1 do autor (E1.1639, commit ff0b3a56). CI do head (run 49020971253): todos verdes, fora `bateria (espera parecer)`, que espera este parecer.

Delta lido (`forge-check parecer delta docs/reviews/v049-atalho-laco-supervisor.md`): intervalo 519becb3..ff0b3a56, no domínio `scripts/jarvis` (1 linha), `tests/mutantes/v049-atalho-laco-supervisor.json` (novo) e `tests/test_sessao_automatica.py`; revalida: sim. Os pareceres de QA e segurança do intervalo ficam com os seus donos.

## Parecer
Aprovado. Os três achados da rodada 1 estão resolvidos:
- A1 (bloqueante, `:113`): spec com um mutante por linha de guarda (L1 a L6: 113, 116, 119, 124, 127, 130); `forge-mutante --cobertura --base 8f45ded7` dá "coberta" nas seis e `--conferir` acha cada trecho no lugar. O teste novo monta um PATH sem tmux e sem `TMUX`: uma abertura, código 137, sem `quedas.log`.
- A2 (recomendado, `:127`): `date` falso que avança o relógio por chamada prova a janela que não vence (passo 500 s: teto na 4.ª queda) e a que vence (passo 2000 s: reabre as 6). O `sleep` falso deixa o teste sem espera real.
- A3 (recomendado, `:124`): 128 entra no teste de reabertura, ao lado de 137.

A linha de código mudada (`:119`, `[[:space:][:cntrl:]]`) é a correção opcional que a segurança propôs no parecer dela: o ESC de um nome de pasta não chega mais cru ao `quedas.log`. Não muda o laço nem os argumentos, e o teste novo a cobre (L3). O cabeçalho do laço e o README seguem certos.

Mutação: o `forge-mutante` recusou rodar com a máquina acima do teto de carga (load1/nproc acima de 0.75), então rodei os 6 mutantes da spec à mão, um por vez, numa cópia do head, com os testes que a spec declara: os 6 morrem. As sondas S1, S2 e S3 da rodada 1 são L1, L5 e L4 e morrem. `tests.test_sessao_automatica.AtalhoReabreNaQueda`: 9 testes, OK. `bash -n` rc 0; `shellcheck scripts/jarvis` rc 0, sem aviso.

AR conferidos (PA-7): AR-1 resolvido (as guardas do diff têm mutante declarado e morto); AR-2 (cada guarda tem teste do ramo de falha, por comportamento, nenhum lê a fonte); AR-4 (o teste fixa `TMUX`, `XDG_STATE_HOME`, a espera e agora o PATH); AR-5 e AR-6 sem ocorrência.
