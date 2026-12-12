---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-segundo-plano-p1a
commit: 2aae2ae3cbe089d91209b55184d1af59efb4b6ce
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (AGENTE-PRESO-ESPERANDO-SHELL, P1a, PR 1402)

Etapa E1.1624, brief v049-tech-lead-863, head 2aae2ae3, base 711643cd. Primeira rodada deste parecer (não havia parecer da branch; `forge-check parecer delta` sem arquivo).

- ci: 2aae2ae3cbe089d91209b55184d1af59efb4b6ce verde

## Parecer
Aprovado. Entrega o P1a dos briefs 826 e 853, nem mais nem menos: `hooks/segundo_plano.py` recusa com `R-TETO` o `SubagentHandback` do subagente com `backgroundTaskId` lançado no próprio transcript e libera, com `segundo_plano: duvida <motivo>` no erros.log, quando não sabe decidir. O hook fica fora do `hooks.json`; P1b (terminado), P1c (válvula) e P1d (registro) não entram.

Pontos que o brief mandou conferir:
- **Tamanho (H1):** `hooks/segundo_plano.py` tem 119 linhas, com o docstring; mais 1 linha do MAPA em `bin/forge-testes`. Dentro do teto, um comportamento só. Fixtures, docs derivados, specs e testes não contam.
- **Fora do hooks.json:** confirmado; o único efeito no registro é o teste abaixo.
- **Fixtures:** `recusa-background-lancado` (saída 2, `R-TETO: segundo plano vivo (bq1w2e3r4)`), `passa-duvida-registrada` (saída 0, dúvida `sem-agente`), `sem-forge-versao` (não age) e `erro-interno` (saída 0, `duvida interno RuntimeError`). A entrega limpa sem shell e sem log fica no teste unitário `Passa.test_entrega_normal_sem_log`.
- **Linha do MAPA:** `hooks/segundo_plano\.py` → `RODAM_OS_HOOKS + ("test_hook_segundo_plano",)`, o mesmo molde das linhas vizinhas (o `RODAM_OS_HOOKS` é o prefixo comum de toda linha de hook).
- **`tests/test_hooks.py` (FORA_DO_HOOKS_JSON) fica.** O teste do `hooks.json` continua exigindo fixture para todo hook registrado: a igualdade `usados - {"_maquina"} == fixtures - FORA_DO_HOOKS_JSON` só tira do lado das fixtures o hook que não está registrado, e o `assertFalse(usados & FORA_DO_HOOKS_JSON)` novo falha no dia em que o P1d registrar o hook sem tirá-lo da constante. Sem ela, o corpus do P1a deixaria o teste vermelho; com ela, a exceção vence sozinha no P1d. São 2 linhas de teste e 1 de constante, dentro do item.
- **Leitura do código:** caminho aceito só nas duas formas do `transcript_path`, com `realpath` do alvo igual ao montado (link recusado), `O_NOFOLLOW | O_NONBLOCK` e `S_ISREG` no `fstat` do mesmo descritor, teto pelo `st_size` e pela leitura limitada, prazo monotônico por linha. A guarda é lista positiva sobre campos (`type == "user"`, `isSidechain is True`, `toolUseResult` objeto, id de texto na forma), sem texto de saída (AR-15); id fora da forma é dúvida `forma` (AR-14). A falha aberta está justificada no docstring e cada dúvida deixa rastro.

Provas rodadas nesta cópia (`/root/.forge-contrib/wt/v049-segundo-plano-p1a-tech-lead-2`):
- `python3 -m unittest tests.test_hook_segundo_plano`: 24 testes OK em 5,1 s; `python3 -m unittest tests.test_hooks -k segundo_plano -k test_hooks_json`: 2 OK.
- `bin/forge-mutante --processos 1` nas três specs: recusou pela carga (`load1/nproc 1.00 no teto 0.75`, nada executado). Matei à mão, numa cópia da árvore, aplicando cada `de` → `para` (trecho único conferido) e rodando os testes declarados: SP1 a SP23, 23 de 23 mortos.
- `bin/forge-mutante --cobertura --base 711643cd`: toda condição do diff coberta por mutante declarado; só a entrada do script (linha 118) isenta.
- CI do head: `gh pr checks 1402` todo verde fora `bateria (espera parecer)`, pendente pelo parecer.

Commits limpos, Conventional Commits em português; fragmento `changelog.d/v049-segundo-plano-p1a.md` no formato; `docs/hooks-fixtures.md` e `docs/indice-forge.md` derivados. Achados recorrentes (PA-7) conferidos: nenhuma classe da lista volta neste diff.
