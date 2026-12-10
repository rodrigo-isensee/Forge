---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-escopo-raiz
commit: 8b6dbd91d9761b7faa6142c765c6d80f531106e8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049-abrir-pr-escopo-raiz (E1.458)

- ci: 8b6dbd91d9761b7faa6142c765c6d80f531106e8 verde
- detalhe: PR 1221 (rascunho), run 47514311199 com headSha 8b6dbd91; `gh pr checks 1221` todos `pass` fora `bateria (espera parecer)`, pendente pelo parecer; suíte não rerrodada aqui (R-REVIEW).

## O que foi revisado
Base-sha 181afe19..8b6dbd91, 2 commits (teste antes, conserto depois): `bin/forge-abrir-pr` (+8 -5, abaixo do teto H1), `tests/test_forge_abrir_pr.py` (classe `RealinhadoComoNoEntrega`), `tests/mutantes/v049-abrir-pr-escopo-raiz.json` (M1, M2) e o fragmento `changelog.d/v049-abrir-pr-escopo-raiz.md`. Classe C pelo `forge-check pr` (sensível da catraca: bin/forge-abrir-pr).

## Conferência
- Faz o que a E1.456 pede: `fora_do_brief` chama `fc.escopo_declarado(texto, ramo, raiz, "HEAD", mb)`, a mesma assinatura do `forge-check entrega` (`escopo_declarado(brief, branch, raiz, head, base_sha)`); o `main` passa `raiz` e o merge-base. O HEAD já é conferido igual ao `origin/<branch>` antes, então "HEAD" e o sha do `entrega` são o mesmo commit. A base é o merge-base, como o `entrega` usa na etapa codigo (`ponto_da_integracao`) e como o próprio diff do abrir-pr já usa.
- Os valores padrão `raiz=None, mb=None` mantêm a chamada antiga (`ForaDoBriefDireto`) no comportamento estrito: sem raiz, o realinhado sai cedo.
- Testes afetados: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_forge_abrir_pr` · Ran 37 tests · OK.
- Mutantes da spec (não rodados, por ordem do brief): M1 troca o merge-base por "HEAD", e a spec nova de outro pedido passaria como realinhada (a base vira o próprio head): o teste de faltas pega. M2 troca a raiz por None, e o caso de hook lido volta a ser falta: a sonda da E1.454 pega. Um mutante por linha de guarda mudada; teste de comportamento, não de texto da fonte.
- Commits em Conventional Commits, português, um comportamento cada; o teste vem antes do conserto.

## Ataques (o conserto não deixa passar arquivo fora do brief)
Rodados contra o head, num arquivo de sondas meu fora da cópia, herdando o `setUp` da classe nova (7 testes, OK; todos esperam a falta e a obtêm):
- A1 spec nova de outro pedido só no head (`v048-z.json`): falta (teste do autor).
- A2 caso `tests/hooks/outra/` que o teste declarado não lê: falta (teste do autor).
- A3 spec de outro pedido já na base, realinhada, mas mutando `outro.py`, fora da linha `arquivos:`: falta `tests/mutantes/v048-w.json` (sonda minha; `spec_realinhada` exige o arquivo mutado no declarado).
- A4 spec de outro pedido com o id do mutante trocado (M1 para M9): falta (sonda minha; os mutantes têm de ser os mesmos na base e no head).
- A5 caso `tests/hooks/parecer/` lido só por um teste fora do declarado (`tests/test_outro.py`): falta (sonda minha; só o teste da linha `arquivos:` ancora o caso).
O teste `tests/test_*.py` no head, que o realinhado agora aceita, já era aceito pelo `aceito` do abrir-pr: nada novo passa por ele. O oráculo `tests/test_oraculo_*` aceito pelo abrir-pr é anterior ao diff e já virou cartão do autor (ABRIR-PR-ACEITA-ORACULO).

## Achados
- A1 (recomendado) bin/forge-abrir-pr:106 · Na etapa codigo o entrega une o escopo dos briefs anteriores da branch (escopo_das_voltas); o abrir-pr lê só o brief dado. Numa volta segue mais estrito (falso bloqueio possível, sem afrouxar). Cartão depois do merge.

## Parecer
Aprovado. O conserto é mínimo, alinha o abrir-pr ao entrega nos realinhados (spec de outro pedido realinhada e caso de hook lido pelo teste declarado) e não abre passagem: os cinco ataques seguem faltas. A1 é recomendado: diferença anterior ao diff, no sentido estrito, vira cartão.
