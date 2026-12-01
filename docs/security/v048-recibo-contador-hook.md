---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-recibo-contador-hook
commit: c499f5491ab45aed00a4f4796a3b055014645125
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (E14.955, PR 1082, revalidação)

Escopo: delta 8371f3b7..c499f549 (`forge-check parecer delta`: nenhum arquivo do domínio mudou; só `tests/test_hook_recibo.py` e o mutante M33) e, a pedido, a mudança em `tests/test_hooks.py::test_hooks_json` da branch contra a develop. A rodada anterior fica no git.

- ci: c499f5491ab45aed00a4f4796a3b055014645125 verde

`gh pr checks 1082` no head c499f549: CI (run 46573753082, headSha conferido) com suíte 1/5 a 5/5, instalação, teto de pulados, árvore provada e bateria em `pass`; a Catraca do mesmo head tem um run anterior `fail` (46573752888) superado pelo run 46575344071 em `success`.

Gatilhos: hook de processo no Stop (controle que analisa entrada: transcrito), canal de volta ao modelo (stderr do `recibo`).

## Achados anteriores
- A1 (recomendado) segue resolvido; `hooks/recibo.py` não mudou desde o parecer anterior.

## Revalidação: o recibo na lista do Stop
- Canal único: `hooks/recibo.py` só sai por `bloquear` (`hooks/recibo.py:117`, que imprime no stderr e sai 2, `hooks/_comum.py:2592-2598`) ou por `executar` (`hooks/recibo.py:121`), que sai 0 sem escrever e, em erro, só registra no erros.log (`hooks/_comum.py:2989-2995`). Sem `print`, `sys.stdout`, `json.dump`, `decision`, `additionalContext` nem `systemMessage` no arquivo; os módulos importados (`meta`, `ordens`, `vigia`) só agem sob `__main__`. Atende ADR 0003, item 1, e o comportamento do Stop descrito no contexto da mesma ADR.
- Volta única: `stop_hook_active` cala (`hooks/recibo.py:110`); fixture `tests/hooks/recibo/segunda-parada-nao-volta.json`.
- Prova dinâmica: `tests/test_hook_recibo.py:83` exige stdout vazio com saída 2 na volta e `:90` exige saída 0 com stdout e stderr vazios no silêncio; `tests.test_hook_recibo` e `tests.test_hooks.Hooks.test_hooks_json` rodados nesta cópia: 37 testes, OK.
- A lista permitida (`tests/test_hooks.py:1555`) ganha só o nome `recibo.py`, e só no Stop; o SessionStart segue igual e o `assertLessEqual` continua barrando qualquer outro script. A trava estática nova (`tests/test_hooks.py:1558`, sem `print(`) é fraca sozinha (não pega `sys.stdout.write`), mas a asserção dinâmica de stdout vazio acima cobre o caminho; não abre outra porta.
- Fora da pergunta, conferido sem achado: o `ordens` passa a avisar sem cortar acima do teto (`tests/test_hooks.py:4576-4582`); já estava na branch nas rodadas anteriores e não muda o canal do hook.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do delta e do recibo, os 37 testes acima. Scanner de segredos e SAST ausentes no ambiente (lacuna; o delta não traz credencial nem configuração).
