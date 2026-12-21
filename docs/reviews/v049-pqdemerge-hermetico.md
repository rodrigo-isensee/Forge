---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pqdemerge-hermetico
commit: ecf6af7b69c50c578bf666c05eb849ffc10829ae
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (E1.3265, PR 1649: PqDeMerge hermético)

Diff lido contra o Base-sha 2409765: `tests/test_volta_por_delta.py` (+16/-2, só o `setUp` e o `gerar` da classe `PqDeMerge`) e `changelog.d/v049-pqdemerge-hermetico.md`. O `bin/forge-check` não muda; nenhuma guarda de código muda, então não há mutante a declarar.

## Achados
- A1 (recomendado) tests/test_volta_por_delta.py:870 · o subteste de merge aceita qualquer `brief gerar: recusado:`, inclusive a do BRIEF-BASE-ATUAL-CONFERIDO; afirmar o motivo P2 (ex.: `(R-REVIEW)` na saída) impede que o caso volte a passar pela recusa errada. Linha anterior ao diff; vira cartão.

## Sondas

## Parecer
Aprovado. Os três pontos do brief, conferidos:

1. **Não lê mais o origin real.** O `gerar` passa `--raiz` e `cwd` do repositório do teste, com `ambiente_limpo()` (sem `GIT_*` herdado, sem config global). Sonda de revisão com um `git` de registro na frente do PATH: o único `ls-remote` do caso roda em `<tmp>/repo` com `origin` = `<tmp>/remoto.git`, o bare do próprio teste.
2. **A BRIEF-BASE-ATUAL-CONFERIDO continua agindo.** Rodei a sonda do autor (`v049-codigo/sonda.py`): em dia, `gerar --etapa codigo` sai 0; com o remoto do teste um commit à frente do `origin/develop` local, sai 1 com `recusado: origin/develop local em 788b83b e o remoto em c0c47cb ... (BRIEF-BASE-ATUAL-CONFERIDO)`. O teste agora fixa o remoto em dia, sem desligar a guarda.
3. **Continua provando o PQ por ancestralidade.** As asserções sobre `pq_de_merge` e a ausência de `--is-ancestor` em `codigo`, `review` e sem etapa não mudaram; o `codigo` volta a sair 0 por estar em dia, não por sorte do origin. Na sonda, as duas etapas de merge são recusadas pelos pareceres ausentes (R-REVIEW, R-QA, R-SEGURANCA), não pela base: o caso segue medindo o P2 (A1 só reforça isso).

`PqDeMerge` local: 2 testes, OK. Commit único em Conventional Commits; fragmento de changelog no formato dos vizinhos. Item bem abaixo do teto H1 (só teste).

- ci: ecf6af7b69c50c578bf666c05eb849ffc10829ae verde
