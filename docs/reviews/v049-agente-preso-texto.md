---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-agente-preso-texto
commit: 2abd075f99129c283b4f2ad55de4029a60bac5e0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049 (PR 1393, P3 do AGENTE-PRESO-ESPERANDO-SHELL, E1.1486)

Diff `ecbe080f..2abd075f`, 5 arquivos, +14 -2, só texto: `skills/qa-testing/comandos.md` (+5),
`skills/esperar-estado/SKILL.md` (regras 3 e 4), `skills/esperar-estado/envio-longo.md` (seção nova),
`tests/config.json` (invariante e motivo) e `changelog.d/v049-agente-preso-texto.md`.

- ci: 2abd075f99129c283b4f2ad55de4029a60bac5e0 verde

## Achados
- A1 (recomendado) skills/esperar-estado/SKILL.md:13 · a regra 3 perdeu a fonte do código 8 (`gh pr checks --help`) sem ponteiro próprio; o trecho foi a envio-longo.md:7, que a SKILL.md cita só nas regras 6 e no envio longo. Diretriz 25 pede ponteiro: acrescentar "(fonte: `envio-longo.md`)" na regra 3.

## Sondas

## Parecer
Aprovado.

- **Diretriz 25 (nenhuma regra apagada):** as duas linhas removidas da `SKILL.md` voltam no diff. A regra 3 mantém o
  comportamento (código 8 = pendente; `no checks reported` também; 4 voltas: `fim=sem-ci`); só a fonte do código 8
  mudou para `envio-longo.md:7`, com "(regra 3)" no título da seção. A regra 4 ganhou o ponteiro ao `pgrep -f` e ficou
  com o resto igual. O ponteiro de volta na regra 3 está no A1, recomendado.
- **Invariante cai sem o texto novo:** com as 4 linhas novas de `comandos.md` apagadas na minha cópia,
  `python3 -m unittest tests.test_forge.RegrasInviolaveis.test_trechos_obrigatorios` dá `FAILED (failures=2)`, nos dois
  trechos (`o laço casa consigo e nunca sai` e `Toda espera em primeiro plano tem teto de 170 s`); com o texto, `OK`.
  O motivo em `invariantes_motivo` traz regra (`R-TETO`) e porquê.
- **Sem trava que lê grafia de comando:** o diff não toca `hooks/` nem `bin/`; `grep -rn pgrep bin hooks` não acha nada.
  Fica conforme a ordem do dono (trava por grafia de comando vai a ideias).
- **A9 (sem `pkill -f`):** o texto não manda usar `pkill`; manda encerrar só pelo id da tarefa do `run_in_background`,
  "nunca pelo texto do comando", o que cobre a mitigação do A9 (encerrar só pelo que você lançou). Nomear o `pkill -f`
  na frase segue como recomendado da segurança, sem achado novo aqui.
- **CI:** `gh pr checks 1393` no head 2abd075f, todos `pass`, fora `bateria (espera parecer)` pendente, que espera
  este parecer.
- Commits: 2, Conventional Commits em português, com a etapa na mensagem. Fragmento de changelog presente.
