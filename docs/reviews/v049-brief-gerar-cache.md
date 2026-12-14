---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-gerar-cache
commit: 716518d67510e733939b43c55d45d0b7a8cd7736
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049, PR 1491 (BRIEF-GERAR-LENTO, PR-B do desenho v049-brief-gerar-cache-lote), revalidação

Etapa E1.2214. Revalidação da volta 1, só no delta f2d326ee..716518d6, lido por `forge-check parecer delta docs/reviews/v049-brief-gerar-cache.md`: no domínio, `changelog.d/v049-brief-gerar-cache.md`, `tests/catraca.py`, `tests/mutantes/v049-brief-gerar-cache.json`, `tests/test_catraca.py` e `tests/test_trilha_forge_check.py`. O commit 716518d6 só tira a linha AR-2 que o autor tinha posto em `docs/engineering/achados-recorrentes.md` (o resultado no delta é zero).

## Achados da rodada anterior
- A1 (bloqueante, rodada 1), bin/forge-check:11944: **resolvido**. O teste `PedidoIlegivelNoGerar.test_pedido_inexistente_recusa_limpo_com_rc_2` chama o `cmd_brief_gerar` com `--gravar` para um pedido que não existe e confere rc=2, a mensagem `brief gerar: não consegui ler`, o nome `naoexiste.md` e nenhum brief gravado. O mutante declarado em `tests/mutantes/v049-brief-gerar-cache.json` troca o `except` da linha 11944 por `ZeroDivisionError`, e o teste morre sob ele (CI: morreu em bin/forge-check:11944). O teste confere o comportamento, não lê o texto da fonte.
- A2 (bloqueante, rodada 1), tests/catraca.py:48: **resolvido**. `"bin/forge_check_"` entra em `PROTEGIDOS` como prefixo, e isso endurece a catraca. O teste `test_modulo_do_forge_check_e_protegido` faz commit em `bin/forge_check_brief_cache.py` e espera a violação `mudança em ...`. O mutante declarado da mesma spec tira a entrada, e o teste morre sob ele (CI: morreu em tests/catraca.py:50). O fragmento do changelog registra a mudança.
- A3 e A4 (recomendado, rodada 1): ficam para as ideias, como decidido no histórico do pedido. Não foram promovidos.

## Parecer
Aprovado. O delta traz exatamente o que a rodada 1 pediu: a linha em `PROTEGIDOS`, o teste do pedido ilegível e os mutantes das duas guardas, sem nada a mais. Não achei bloqueante novo no delta.

Regras "ferramenta" citadas pela saída, sem refazer: os dois jobs `mutação (specs do diff)` deram verde no run 49402781955 (os mutantes das duas guardas morreram). A `catraca (conferência)` deu verde. O vermelho da catraca no head vem só do rótulo `afrouxa-regra`, que está pendente com o dono, e não conta como vermelho do código. Rodei à mão só os dois testes novos (OK). O `forge-mutante` local não rodou: o semáforo achou a máquina acima do teto (load1/nproc 1,00).

- ci: 716518d67510e733939b43c55d45d0b7a8cd7736 verde
Run CI 49402781955 no 716518d6: todos os jobs com sucesso, inclusive `bateria (python 3.14)`, `teto de pulados` e as 10 partes da suíte; os jobs de push na develop ficaram como skipped.
