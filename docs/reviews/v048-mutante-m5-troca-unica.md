---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-mutante-m5-troca-unica
commit: 45fd575ddfd90a0bb418c73337eafe5c8e5520fd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.737, PR 1056, 1ª rodada no head 45fd575d)

Escopo lido: `git diff f8e02d1d..45fd575d` (Base-sha do brief): `tests/mutantes/v0480-fechar-limpar-clone.json` (M5 em lista vira M5 e M5-2 de troca única) e `changelog.d/v048-mutante-m5-troca-unica.md`. Item da etapa E14.730. Sem código de produção no diff (H1: 0 linhas).

## Verificação
- CI na 1.ª rodada: não verde. No descendente c46bb60f (só `docs/qa/`), `catraca (conferência)` e `catraca` vermelhos (run 46429706772, R-CONTRIB no texto do PR) e a suíte 1/5 a 5/5 pendente; o run do 45fd575d (46428800652) segue `in_progress`. Sem CI verde, não aprova.
- Mutantes, com o `bin/forge-mutante` da `origin/main` (24d716b5) sobre a spec do head: `M5 · morreu · bin/forge-fechar:768` e `M5-2 · morreu · bin/forge-fechar:737`, rc=0. Com o da branch, a spec inteira: 8 de 8 mortos (M1 a M6, M5-2, M13), rc=0.
- Leitura da spec pela main: `--conferir --base f8e02d1d` rc=0 ("o trecho de cada spec do diff está no lugar"); `--cobertura` e `--conferir --todas` sem traceback no base e no head.
- Catraca da main (`tests/catraca.py --modo regras --base origin/main`), a mesma conta da promoção: no head do base f8e02d1d, `AttributeError: 'list' object has no attribute 'encode'` em `bin/forge-mutante:615` (reproduz o defeito); no 45fd575d, sem traceback.

## Leitura (checklist)
1. Escopo: só a spec, como a E14.730 pede. Mesmo comportamento: o M5 antigo trocava as duas guardas `lida` juntas (a origin nunca lida); agora cada guarda tem o seu mutante, cada um morto sozinho por um teste do seu caminho: M5 (`limpar_clones`, antes do `ancestral`) pelo teste do head mesclado que esta cópia só lê depois da busca; M5-2 (`preso_na_copia`, chamado pelo `limpar_antigos`) pelo commit enviado por outra cópia, que só as pontas lidas agora cobrem. A prova fica mais forte que o par: cada guarda morre sozinha.
2. Regras: fragmento em `changelog.d/` com o nome da branch; `CHANGELOG.md` intocado; o `de` de cada mutante aparece uma vez em `bin/forge-fechar` (`--conferir`).
7. Testes: os dois testes citados existem e são de comportamento por subprocesso (`tests/test_fechar_limpar_clone.py:48`, `tests/test_forge_fechar.py:368`).
9. Commit: um, `fix(mutantes)`, coerente.

## Revalidação
Delta lido: `forge-check parecer delta docs/reviews/v048-mutante-m5-troca-unica.md`, intervalo `45fd575d..f1c11762`: "delta: nenhum arquivo do domínio mudou" (só os pareceres de QA c46bb60f, review e6bc95db e segurança f1c11762).

- A1 resolvido: o corpo do PR 1056 (editado com `gh pr edit`, sem commit) tem `## Projeto de origem` (o Forge, promoção da 0.48.3, E14.730, A1 e S1 do review da leva) e `## Como medir` (8 de 8 mortos com o forge-mutante do head e da main; catraca da main sem traceback). `catraca (conferência)` e `catraca` verdes no run 46430641399.
- ci: 45fd575ddfd90a0bb418c73337eafe5c8e5520fd verde via f1c11762e09d7679b4df97e13651f422ec160ed5
- Run 46430597622 no f1c11762: suíte 1/5 a 5/5, instalação, bateria python 3.14, passos e verificações longas verdes; fora `bateria (pareceres)` e `bateria`, que esperam o parecer.

## Achados
- A1 (bloqueante) .github/pull_request_template.md:1 · O corpo do PR 1056 não tem `## Projeto de origem` nem `## Como medir` preenchidos (R-CONTRIB): `catraca (conferência)` vermelho no run 46429706772. Corrigir só o corpo (`gh pr edit 1056 --body-file`), sem commit; o run seguinte confere.

## Parecer
1.ª rodada: reprovado só pelo A1 (texto do PR, catraca vermelha) e pelo CI ainda não verde. A spec está certa: lida pelo `forge-mutante` e pela catraca da main sem traceback, e os dois mutantes novos morrem, cada um com o seu teste.

Revalidação: aprovado. O A1 foi corrigido no corpo do PR, a spec não mudou desde a 1.ª rodada e o CI do head está verde.
