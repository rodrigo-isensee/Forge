---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c4
commit: c0e9406db556f1a5170e4775be790397a81102eb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049, 4º corte da mescla automática (RB6, E1.2945)

Revalidação do PR 1599 no head `c0e9406d`, só o delta desde o parecer reprovado (`4d45642f`). Delta lido com `forge-check parecer delta docs/reviews/v049-mescla-automatica-c4.md` (intervalo `4d45642f..c0e9406d`, `revalida: sim`): no domínio, só `tests/mutantes/v049-merge-esperar-pareceres.json`, `tests/mutantes/v049-mescla-automatica-c3-2.json`, `tests/mutantes/v049-mescla-automatica-c4.json` e `tests/test_fechar_automatico.py`. Nenhuma linha de `bin/` mudou.

## Leitura do delta
- **A1 (resolvido).** O `de` do mutante da guarda "head novo que não descende do conferido" (`tests/mutantes/v049-merge-esperar-pareceres.json`) passou a `$nome_de`, como a linha de `bin/forge-fechar`. Os três mutantes de pasta de `tests/mutantes/v049-mescla-automatica-c3-2.json` passaram a `for pasta in reviews qa security; do parecer_aprovado_puro`, único na fonte (`bin/forge-fechar:2749`); a linha do `parecer_herda_so_parecer` (`:2750`) fica fora. O `ConferirTodas` passou local e no CI, e a mutação das três specs do diff passou no CI.
- **A2 (resolvido).** `README.md` virou `docs/x.md` no subTest de `tests/test_fechar_automatico.py:473`; o caminho continua fora de parecer, então o teste prova o mesmo ramo. `test_reval_delta` passou.
- **A3 do QA (aceito).** A spec c4 declara equivalente o mutante do `die` de `bin/forge-fechar:2718` (`parecer_herda_so_parecer` sem `commit:` guardado). Conferi a fonte: em `elegivel_automatico`, `commits_pareceres` é zerado e o laço de `:2749` chama `parecer_aprovado_puro` para as mesmas três pastas do laço de `:2750`; cada chamada para com `die` ou grava uma linha `<pasta> <40 hex>` já validada pelo mesmo regex (`:2709`). Logo, no laço seguinte o valor sempre existe e casa, e o `die` não se alcança pelo CLI. É defesa em profundidade; a equivalência está justificada no campo `equivalente`.
- **A3 do review (resolvido).** O comentário de `tests/test_fechar_automatico.py:465` agora diz que quem para é o RB4 e que a guarda do RB6 é provada pelos outros arquivos.
- **Afrouxamento real: não.** O delta só realinha o `de` de mutantes à fonte atual (a guarda segue igual e segue morta pelo teste no CI), troca um caminho de exemplo no teste e declara equivalente um mutante sem caminho de execução; nenhuma guarda sai nem nenhum arquivo protegido muda (a catraca passou).

## Parecer
Aprovado. Os dois bloqueantes da 1.ª rodada foram corrigidos e a recomendação, atendida; a equivalência declarada se sustenta na leitura da fonte. Prova local no head: `python3 -m unittest tests.test_forge_mutante.ConferirTodas tests.test_reval_delta` com 22 testes OK. CI do head (run 50500680876) todo verde, incluídas as 10 partes da suíte, a mutação das três specs do diff e a catraca.

- ci: c0e9406db556f1a5170e4775be790397a81102eb verde
