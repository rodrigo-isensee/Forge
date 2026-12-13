---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-agente-preso-texto
commit: 2abd075f99129c283b4f2ad55de4029a60bac5e0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049 (PR 1393, P3 do AGENTE-PRESO-ESPERANDO-SHELL, E1.1488)

1ª rodada, head 2abd075f. Li o diff inteiro contra a develop (base ecbe080f): `skills/qa-testing/comandos.md` (+5), `skills/esperar-estado/SKILL.md` (regras 3 e 4), `skills/esperar-estado/envio-longo.md` (seção nova), `tests/config.json` (invariante e porquê novos) e o fragmento do changelog. Nada em `hooks/`, `bin/`, `scripts/` nem `.github/`. CI do head pelo `gh pr checks 1393`: suíte 1 a 10, instalação, bateria e catraca verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

- ci: 2abd075f99129c283b4f2ad55de4029a60bac5e0 verde

## Gatilhos
Gatilhos: nenhum de código; texto de skill que orienta encerrar processo (A9 dos ataques E1.1468)

## Achados
- A1 (recomendado) skills/qa-testing/comandos.md:25 · A frase do A9 ("Encerre só o que você lançou, pelo id da tarefa..., nunca pelo texto do comando") não está no invariante novo (tests/config.json:786, que cobre só as frases 1 e 4): pode sumir com a suíte verde. Some "nunca pelo texto" ao invariante.

## Sondas

## Detalhe dos achados
**A9 (sem `pkill -f`): cumprido no texto.** `skills/qa-testing/comandos.md:25-26` manda encerrar só o que o agente lançou, pelo id da tarefa do `run_in_background`, "nunca pelo texto do comando, que pega o mesmo teste de outro agente". Nenhum arquivo do PR sugere `pkill` ou `pgrep -f` como ação: `grep` de `pkill|pgrep` nos arquivos tocados acha só as duas proibições (`comandos.md:24` e `SKILL.md:14`). Encerrar pelo id da tarefa é mais estreito que o pid gravado que o A9 propunha: o id só alcança tarefa desta sessão.

**A1.** Caminho: uma edição futura (resumo por teto de caracteres, por exemplo) apaga a frase de encerramento e a suíte segue verde; o agente volta a encerrar por texto de comando e mata o teste de outro QA, o caso real do A9. Severidade baixa (disponibilidade do trabalho de outro agente, sem segredo nem branch). Correção mínima: acrescentar `"nunca pelo texto"` à lista de `skills/qa-testing/comandos.md` em `tests/config.json:786` (lista completa depois: `"o laço casa consigo e nunca sai"`, `"Toda espera em primeiro plano tem teto de 170 s"`, `"nunca pelo texto"`). Esforço P. Dono: o autor do PR.

**Nenhuma regra antiga apagada (diretriz 25).** Regra 3 da `SKILL.md`: só saiu o parêntese da fonte do código 8, que está inteiro em `envio-longo.md:6-7` (seção nova "O código 8 do `gh pr checks` (regra 3)"). Regra 4: só ganhou o trecho "sem `pgrep -f`" com ponteiro; o resto é igual byte a byte. `comandos.md` e `envio-longo.md` só ganharam linhas.

**O invariante cai sem o texto novo.** Busca dos padrões do `tests/config.json:786` no `comandos.md` da base ecbe080f: os dois ausentes; no head, os dois presentes.

**Sem trava que leia grafia de comando.** O PR não toca `hooks/` nem a `conformidade`/`pesado`; o invariante lê a skill, não o comando de ninguém (ordem do dono, linhas 413 e 468 do pedido).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `grep` e busca dos padrões do invariante em base e head. Faltam no PATH gitleaks, zizmor, semgrep e osv-scanner (lacuna); o delta é só texto, sem segredo, dependência nem workflow.
