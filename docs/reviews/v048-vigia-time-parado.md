---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-time-parado
commit: ce20bff602a67168408c3ed28a0db8b0ae63c684
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.469, PR #1024, 1.ª rodada no head ce20bff6)

Escopo: HOOK-TIME-PARADO-DESATUALIZADO (E14.445). `prs_parados` em `hooks/vigia.py` tira da parte "PR sem agente" o PR que o quadro dispensa (`prs_dispensados`, sem rede), com teste novo em `tests/test_hook_vigia.py` e quatro mutantes em `tests/mutantes/v048-vigia-time-parado.json`.

- ci: ce20bff602a67168408c3ed28a0db8b0ae63c684 verde

## Achados
- A1 (bloqueante) hooks/vigia.py:712 · marca casa por substring, sem negação nem limite de palavra: "ainda não mesclado" conta como mesclado e "esperado" como espera. O quadro real tem "#1011 (rascunho), ainda não mesclado" e o hook o dispensa; esconde PR parado (S1 a S3).
- A2 (recomendado) hooks/vigia.py:702 · "não sela" não é marca de espera nem de mesclado: no quadro real dispensa o #1015 pela linha do defeito do selo. Restrinja as marcas ao que o pedido define ou registre a decisão no PR.
- A3 (recomendado) hooks/vigia.py:708 · a dispensa vale enquanto o texto existir em qualquer coluna, inclusive em Pronto: o cartão que descreve o próprio defeito dispensa #1003 e #1011 para sempre, e "#988 espera o conserto" segue dispensando depois do conserto. Cartão para limitar o alcance.
- A4 (recomendado) hooks/vigia.py:696 · o quadro (cerca de 0,7 MB) passa a ser lido duas vezes por Stop (aqui e na linha 763); ler uma vez e passar o texto.

## Sondas
- S1 · prs_dispensados('| X | PR aberto: #1020 (rascunho), ainda não mesclado |') · espera: set() · obtido: {1020}
- S2 · prs_dispensados('| X | #1020 não mesclado, CI vermelho |') · espera: set() · obtido: {1020}
- S3 · prs_dispensados('| X | #1020 CI vermelho, resultado esperado era verde |') · espera: set() · obtido: {1020}

## Parecer
Reprovado por A1. A estrutura é boa: um comportamento, 21 linhas de código, sem rede, quadro ausente tratado (texto vazio) e o filtro aplicado antes da guarda da branch ocupada. A falha está no casamento da marca: `any(marca in _normal(trecho) ...)` aceita a marca negada e a palavra mais longa, e o quadro real já traz o caso ("ainda não mesclado" junto do #1011). Sugestão: casar a marca com limite de palavra (`\b`) e recusar o trecho em que "não" ou "ainda não" precede a marca; teste com "ainda não mesclado" e "esperado" no mesmo trecho do número, que precisam seguir no aviso. A2 a A4 não devolvem e viram cartão depois do merge.

Conferido:
- CI do head ce20bff6 (`gh pr checks 1024`, rc=0): todos os checks concluídos e verdes, incluindo as cinco partes da suíte, instalação, "bateria (passos)" e "catraca (conferência)".
- Testes do diff, rodados à mão: `python3 -m unittest tests.test_hook_vigia tests.test_hook_vigia_f4`, 50 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-vigia-time-parado.json` no head: os quatro mutantes morreram (filtro do dispensado, linha 697; marca do trecho, linha 712; separadores do trecho, linha 703; quadro ausente, linha 711, este por erro do teste sob o mutante, o que vale porque o teste passa sem ele).
- Quadro real (`~/.forge-contrib/KANBAN.md`) contra os PRs abertos (`gh pr list`): ficam fora #1003, #1011 e #1015; ficam no aviso #1019 a #1026.
- Commits em Conventional Commits, em português, com a etapa; fragmento em `changelog.d/` presente; sem `CHANGELOG.md` editado.
