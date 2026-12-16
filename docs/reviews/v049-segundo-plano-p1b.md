---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-segundo-plano-p1b
commit: 76a95fdce6c4bca94c423cd92e7cbcb099259a00
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049 (AGENTE-PRESO-ESPERANDO-SHELL, P1b, PR 1557)

Etapa E1.2496, brief v049-tech-lead-1287, head 76a95fdc, base 32744177. Primeira rodada deste parecer (sem parecer anterior da branch). Instância distinta do autor (E1.2491).

## Achados
- A1 (recomendado) hooks/segundo_plano.py:98 · Linha no campo do Claude Code (origin.kind ou commandMode task-notification) cujo texto não casa TERMINO com status algum cai calada em "vivo" e recusa; pelo AR-14 a forma nova pede dúvida `forma`, que libera. Vale tratar antes do P1d, com teste.

## Sondas

## Parecer
Aprovado. Entrega o P1b do E1.2491, nem mais nem menos: `lancados()` deixa de contar o shell cuja notificação de término está no transcript do próprio agente. O hook segue fora do `hooks.json`; não toca `hooks/conformidade.py` nem `hooks/hooks.json`; P1c (válvula) e P1d (registro) não entram.

Pontos conferidos:
- **Requisito:** a sonda da E1.2487 (lançado e terminado com rc=0) virou `Terminado.test_lancado_e_terminado_rc0_passa`, nas duas formas do campo (linha `user` com `origin.kind` e `attachment` com `commandMode`); o mutante que devolve `ids` sem filtro (spec `-p1b.json`, guarda da linha 108) a mata. Os A1 e A2 do review E1.1392 são do PR 1385 (cobertura por operando, `bin/forge-mutante`), não deste hook: a justificativa do autor de não os trazer confere com o histórico (linha 2767 do pedido).
- **Leitura do código:** lista positiva sobre campos (AR-15): o término só vale em linha de sidechain, no campo que só o Claude Code escreve, com texto `str`, status de fim (`completed|failed|killed|stopped`) e para o próprio id; texto de saída do Bash e fala do agente não terminam (15 casos em `test_so_o_campo_do_claude_code_termina`). A regex ancora o bloco linha a linha; o `<summary>` vem escapado, então o comando do agente não forja bloco. A ordem do laço (término lido antes do filtro de `type == user`) mantém o lançado só de linha `user`.
- **Tamanho (H1):** `hooks/segundo_plano.py` +26 −10, um comportamento só. Testes, specs e docs não contam.
- **Guardas do diff e mutantes:** um mutante por operando das guardas novas (linhas 76, 77, 78, 82, 96, 99 e 108, mais o status da regex), 8 em `tests/mutantes/v049-segundo-plano-p1b.json` e os 5 excedentes em `tests/mutantes/v049-segundo-plano-p1b-2.json`, como manda a regra das 8. Julguei o `-2.json` (fora da lista do brief do autor): cada mutante troca um operando distinto (tipo da linha e `isinstance` do `origin`, do `message` e do `attachment`), e o teste declarado o mata por asserção (recusa esperada) ou pela exceção que vira `duvida interno` e libera. `bin/forge-mutante --cobertura --base 32744177`: toda condição do diff coberta por mutante declarado, rc=0; o CI provou os dois specs (`mutação (specs do diff)` verde nos dois).
- **`docs/indice-forge.md`** (fora da lista do brief do autor): derivado; a linha do `segundo_plano.py` repete o cabeçalho do docstring, e `scripts/gerar-derivados.py --conferir` deu rc=0 nesta cópia.
- **Fragmento** `changelog.d/v049-segundo-plano-p1b.md` no formato, seção `Corrigido`.
- **Commits:** quatro, Conventional Commits em português, teste antes do código, mutantes e docs em commits próprios.

Provas nesta cópia (`/root/.forge-contrib/wt/v049-segundo-plano-p1b-tech-lead-2`): `python3 -m unittest tests.test_hook_segundo_plano`, 30 testes OK em 14,3 s.

Sobre o A1: hoje o hook não está registrado, então nenhum agente fica preso; o risco nasce no P1d. Sugestão: na linha reconhecida pelo campo, sem bloco `<task-notification>` que case a forma (com qualquer status), levantar `Duvida("forma")`; o status fora do fim continua recusando, como o teste do `running` exige.

- ci: 76a95fdce6c4bca94c423cd92e7cbcb099259a00 verde
`gh pr checks 1557`: todos verdes fora `bateria (espera parecer)`, pendente pelo parecer.
