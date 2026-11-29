---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-time-parado
commit: 70eb121b0dd5684ab387044f7c999f360a5dcbf2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.550, PR #1024, volta 1 no head 70eb121b)

Escopo: HOOK-TIME-PARADO-DESATUALIZADO (E14.445), volta 1 dos achados da 1.ª rodada (E14.469, reprovada no head ce20bff6 por A1). `prs_dispensados` em `hooks/vigia.py` casa a marca por palavra inteira e fora da negação, dispensa só o PR a que a marca se refere e, nas colunas Pronto e Fechado sem entrega, conta só a marca de mesclado; o Stop lê o quadro uma vez e o passa a `prs_parados`.

- ci: 70eb121b0dd5684ab387044f7c999f360a5dcbf2 verde

## Revalidação no head 70eb121b (delta lido)
Delta lido: `forge-check parecer delta docs/reviews/v048-vigia-time-parado.md`, intervalo ce20bff6..70eb121b; no domínio `changelog.d/v048-vigia-time-parado.md`, `hooks/vigia.py`, `tests/mutantes/v048-vigia-time-parado.json`, `tests/mutantes/v048-vigia-time-parado-2.json` e `tests/test_hook_vigia.py`.

Achados da 1.ª rodada:
- A1 (bloqueante): resolvido. As três sondas S1 a S3 viraram testes (`MarcaDoProprioPr`) e devolvem `set()`; a marca é `\b...\b` com `(?<!\bnão )` (`hooks/vigia.py:708`), e "#988 espera o conserto do #1011" dispensa só o #988 (o achado de segurança A1, a S4).
- A2 (recomendado): resolvido. "não sela" saiu das marcas; o #1015 volta ao aviso no quadro real (M10 guarda).
- A3 (recomendado): resolvido na parte da espera: nas colunas encerradas só "mesclado"/"mesclou" contam (M2, M9, M13).
- A4 (recomendado): resolvido. `aviso_time_parado` lê o quadro uma vez (`hooks/vigia.py:782`) e o passa por `quadro`; o teste `AvisoUmaLeitura` conta uma leitura (M11, M12).

Mudança aceita: o quadro agora é lido também com agente rodando; ilegível, o aviso inteiro cala e o erro vai ao erros.log, em vez de calar só os cartões. Está no PR e segue a regra de dúvida que não bloqueia.

O par 50c962b (isenção) e 70eb121 (revert) não deixa resto: `git diff 7dbc2c19 70eb121b` sai vazio.

## Achados
- A5 (recomendado) hooks/vigia.py:709 · a negação só vale colada à marca: "#1020 ainda não foi mesclado" e "#1020 nao mesclado" (sem acento) dispensam o #1020. O quadro real não traz a forma hoje; cartão para aceitar até duas palavras entre "não" e a marca e a grafia sem acento.

## Parecer
Aprovado. O delta faz o que a volta pedia, nem mais: 30 linhas de código em `hooks/vigia.py`, um comportamento (a marca do quadro dispensa só o seu PR), sem rede, e cada guarda mudada tem mutante declarado com teste do ramo de falha. A5 não devolve e vira cartão depois do merge.

Conferido:
- CI do head 70eb121b (`gh pr checks 1024`, rc=0; `headRefOid` igual ao Revisar-sha): todos os checks concluídos e verdes, incluindo as cinco partes da suíte, instalação, "bateria (passos)", "catraca (conferência)" e "teto de pulados".
- Testes do diff, à mão: `python3 -m unittest tests.test_hook_vigia tests.test_hook_vigia_f4`, 56 testes, OK.
- `bin/forge-mutante` nas duas specs no head: M1 a M13 morreram (M4 por erro do teste sob o mutante, que passa sem ele).
- Quadro real (`~/.forge-contrib/KANBAN.md`) contra os PRs abertos (`gh pr list`: 1015, 1024, 1027, 1031 a 1033, 1035): nenhum é dispensado; os dispensados vão até o #1014.
- Sondas extras de leitura: "não entregue pelo #1002" não dispensa; "#988 depende de #1011" dispensa só o #988; "NÃO MESCLADO" e "não  mesclado" (dois espaços) não dispensam, pela normalização.
- Commits em Conventional Commits, em português, com a etapa; fragmento em `changelog.d/` atualizado; sem `CHANGELOG.md` editado.
