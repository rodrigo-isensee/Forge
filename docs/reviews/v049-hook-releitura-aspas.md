---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-hook-releitura-aspas
commit: 6ec29155d46563d146f3f19d1648a3cb85ec3de3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (releitura das aspas de fora no hook conformidade, PR 1441)

Etapa E1.1870, brief v049-tech-lead-1006, head 6ec29155. É a primeira rodada deste revisor. O diff contra a develop (merge-base a38a4377) tem 6 arquivos, com 510 linhas a mais e 1 a menos. Contagem por severidade: 0 bloqueantes, 0 recomendados.

- ci: 6ec29155d46563d146f3f19d1648a3cb85ec3de3 verde

## Parecer
Aprovado. `aspas_de_fora_literais` (hooks/conformidade.py:673) troca por `_` cada aspa simples que fica fora dos `$(…)` da palavra que o shlex já tirou das aspas. Ali essa aspa é literal para o bash. O fim de cada `$(…)` é achado como o bash o acha: aspas de dentro, barra e parênteses contados. A função é linear e cada volta avança. A releitura nova (hooks/conformidade.py:2932) só soma: a releitura antiga continua no lugar, e a nova só roda quando a palavra tem `'` e a forma trocada difere. Com isso, a mudança não libera nada que antes era recusado, e o corpus sem aspa simples não paga a volta extra.

- Antes de começar: `gh pr view 1441 --json headRefOid` deu 6ec29155, o Revisar-sha.
- CI: o run 49155918978 está `success` no 6ec29155, com as 10 partes da suíte, a bateria, a instalação, o teto de pulados e a catraca/conferência. Só falta `catraca (espera rótulo)`, que depende do rótulo do dono.
- Teste novo: `python3 -m unittest tests.test_hook_releitura_aspas` rodou os 13 testes, OK. Os casos usam o bash como oráculo, com uma sentinela: cada forma recusada roda a carga no bash e cada forma legítima não roda. Os 32 ataques que já eram recusados continuam recusados. Os testes por ramo da função conferem a saída exata.
- Guardas: `bin/forge-mutante --cobertura --base a38a4377` deu rc=0, com as 15 linhas de guarda do diff cobertas pelas specs `tests/mutantes/v049-hook-releitura-aspas.json` (8 mutantes) e `tests/mutantes/v049-hook-releitura-aspas-2.json` (16 mutantes). O log do autor mostra os 8 mutantes da primeira spec mortos no 9925f13f. A segunda spec eu não rodei: o `forge-mutante` saiu sem executar nada, com o semáforo da máquina indisponível no sandbox. A prova do item vale pelo CI, conforme a decisão do dono de 13/12 15:56.
- Sondas de borda que fiz, sem achado: um padrão de `case` dentro de `$(…)` faz a função fechar o `$(…)` cedo. O efeito só pode ser uma recusa a mais, nunca uma liberação. E o comando inteiro já era recusado antes pela regra de aspas sem par. Comentário `#` e crase dentro do `$(…)` ficam fora da contagem, e isso já está declarado no PR em "O que não foi verificado".
- Tamanho (H1): são cerca de 35 linhas de código (34 no hook e 1 no `bin/forge-testes`), dentro do teto e com um comportamento só.
- Regras de leitura do `praticas.md` que alcançam o diff: nada a apontar. A docstring diz o contrato e o custo, o fragmento está em `changelog.d/` e o PR traz o critério de reversão: recusa falsa relatada leva a reverter o commit do hook.
