---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-selo-ej34-sonda
commit: 15c276c77bf437cd9fb1fee09a5af54a5be4215e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048, família do selo: texto citado dos pareceres conferidos fora do EJ 34, da escrita e da citação (PR #1017), volta 1

E14.423 (tech-lead): [branch melhoria/v048-selo-ej34-sonda] review delta da volta 1 do #1017 (até 15c276c7: medida do corpus com prova) (E14.423).

Revalidação do head 15c276c7. Delta lido: `forge-check parecer delta` deu `38ce9041..15c276c7`, com 2 arquivos no domínio: `tests/apoio_volta_unica.py` e `tests/provas/v0479-corpus-custo.md`. Fora do domínio: os três pareceres da 1ª rodada. `bin/forge-check` não muda no delta (`git diff --quiet 38ce9041..15c276c7 -- bin/`).

## Achados
- A2 (recomendado) bin/forge-check:9755 · na escrita e no EJ 34 a sonda conferida perde só a entrada; a espera segue lida, enquanto na citação sai inteira (com a espera conferida). Caminho de worktree na espera de sonda do parecer ainda recusaria: alinhar com `sem_citacao_conferida` ou registrar o porquê.

## Conferido
- A1 da 1ª rodada (medida do corpus): resolvido. `MEDIDA_DO_CORPUS["interpretador"]` passa de 6092831 a 6094490 (+1659, o mesmo valor que a S1 da 1ª rodada mediu no 38ce9041); os outros campos e o `RUIDO_DO_CORPUS` não mudam. A linha de histórico em `tests/apoio_volta_unica.py:239-241` segue o formato das anteriores e a conta acumulada fecha: +22352 + 1659 = +24011 sobre 5897219, 0,407%, abaixo do 0,5% da decisão do time.
- Prova em `tests/provas/v0479-corpus-custo.md`, seção "SELO-EJ34-SONDA": medida da develop 87b03dc7 (6092831) e do head com a lógica do 38ce9041 (6094490), log sem edição, subprocessos 4607 abaixo do teto 4631, e o valor do CI com um nível a mais do tmp (6094950, +460) bate com o que o run do 38ce9041 mediu.
- Sonda da 1ª rodada refeita no 15c276c7: `python3 -m unittest tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`, 1 teste, OK.
- Sem guarda nova no delta (só uma constante e comentário): sem mutante a declarar. Tamanho: o delta muda 1 linha de código.
- ci: 15c276c77bf437cd9fb1fee09a5af54a5be4215e verde
- CI lido em `gh pr checks 1017`, run 46279100604 com headSha 15c276c7: suíte 1/5 a 5/5, bateria (passos, python 3.14, verificações longas), instalação, teto de pulados, árvore já provada, catraca (conferência) e catraca (espera rótulo) verdes. `bateria (pareceres)` e `bateria` ficam de fora porque esperam os pareceres.

## Parecer
Aprovado. O delta resolve o único bloqueante da 1ª rodada (A1): a medida do corpus sobe pelo custo exato da mudança, com histórico e prova, sem mexer na lógica, e a parte 4/5 do CI fica verde no head. O A2 segue recomendado e vira cartão depois do merge. `bin/forge-check` é protegido: o rótulo do time vem depois das revisões.
