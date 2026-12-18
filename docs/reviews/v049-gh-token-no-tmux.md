---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-gh-token-no-tmux
commit: 545a4f036c0d51422b422ece87a0ad99264aeab5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2827, JARVIS-FORGE-GH-TOKEN-NO-TMUX, PR 1590)

Primeira rodada, diff inteiro `573b5309..545a4f03` contra a `develop` (5 arquivos: `scripts/jarvis-forge`, `bin/forge-testes`, `tests/test_jarvis_forge_gh_token.py`, `tests/mutantes/v049-limpeza-jarvis-forge.json`, `changelog.d/v049-gh-token-no-tmux.md`). Classe C (`forge-check classe`: sensível da catraca em `bin/forge-testes` e `scripts/jarvis-forge`). Conferido contra os ataques A1 a A10 de `docs/security/ameacas/v049-jarvis-forge-gh-token-no-tmux.md`.

## Achados
- A1 (recomendado) scripts/jarvis-forge:390 · Guardas novas de 389 a 406 sem mutante declarado (a cobertura só vê o hunk, como texto em :19 e :388). Sondas: o `|| gh_token=""` de :390 e o `&& [ -n "$repo" ]` de :398 sobrevivem à troca; falta caso com stdout e saída não zero do gh e caso com origin sem URL.
- A2 (recomendado) scripts/jarvis-forge:398 · O `[ -n "$repo" ]` vem depois do `gh api "repos/$repo"`: com origin sem URL, chama `repos/` com o token à toa antes de cair no aviso. Inverter a ordem (testar o repo antes da chamada).
- A3 (recomendado) scripts/jarvis-forge:2 · Ajuda (linhas 2 a 16) e README:37 não dizem que o jarvis-forge agora lê o token do login do gh e descarta o GH_TOKEN do terminal: o `export GH_TOKEN` do comando de reabrir fica sem efeito no Forge. Uma frase em cada, sem mexer na decisão de 04/12.

## Ataques do modelo, item por item
- A1 e A2 (argv e ambiente do tmux): o token é lido depois do `exec tmux` (:367), na reentrada, e só entra por prefixo de ambiente (:398, :400, :409); nenhum `set-environment`, `-e` ou `update-environment`. Teste de sessão nova grava o argv do tmux falso e não acha a sentinela.
- A3 e A5 (log, arquivo): a saída do gh vai só para a variável; os avisos não repetem a saída; busca recursiva da sentinela no diretório do teste dá zero.
- A4 e A7 (filhos e token herdado): `unset` dos quatro nomes em :19, antes de qualquer filho; o teste com `STUB_SERVIDOR_GH=velho` prova que o gh lê sem GH_TOKEN e que o claude recebe a sentinela, não o velho; forge-check e forge-sempre-atual falsos rodam sem token.
- A6 (Admin): avisa com a conta saneada (`tr -cd`), sem barrar, nos três casos testados (true, false, falha); conta aceita em portão segue a dona do origin (ADR 0019), intocada.
- A9 (malformado): regex de uma linha sem espaço nem controle, 1 a 255; seis casos testados (saída 1, vazia, duas linhas, ESC, espaço, 256).
- A10 (reanexação): com `has-session` verdadeiro o `exec tmux` sai antes de :388; teste confirma que o gh não recebe `auth token`.
- A8 e A11: sem `server-access` nem socket compartilhado no script; A11 segue fora do cartão, como o modelo registra.

## Sondas

## Parecer
Aprovado. O defeito do cartão (o `export` depois do servidor tmux no ar não chega ao claude) fica corrigido sem pôr o token em argv, no servidor tmux, em arquivo ou em filho de terceiros, e cada ataque do modelo tem teste de comportamento. Os três achados são recomendados: nenhum prova defeito; viram cartão depois do merge.

Afrouxamento real: não. A spec `tests/mutantes/v049-limpeza-jarvis-forge.json` só troca o `de` da guarda "sem exec no fim" pela linha nova (:409), com o mesmo `para` e o mesmo teste, e o job de mutação das specs do diff ficou verde; `bin/forge-testes` só acrescenta `test_jarvis_forge_gh_token` ao mapa de `scripts/jarvis-forge` e à lista do FORGE_CHECK.

Tamanho (H1): cerca de 25 linhas de código no script e 2 no mapa, um comportamento; dentro do teto. Commits: dois, Conventional Commits em português, separando a correção do ajuste de mapa e spec.

Cobertura e mutação rodadas aqui (só o diff): `bin/forge-mutante --cobertura --base 573b5309` deu `texto sem mutante` em `scripts/jarvis-forge:19` e `:388` e `coberta` em `:409` pela spec acima, como o brief previa. Sondas do review (spec fora do repositório, 9 trocas, só com `tests.test_jarvis_forge_gh_token`): morrem a remoção do `unset` de :19, o `if command -v gh` de :389, a regex de :392 (inclusive o teto 255 para 256), o `= true` de :399 e o `if [ -n "$gh_token" ]` de :409; sobrevivem :390 e :398 (A1) e o `unset gh_token` de :410, equivalente (a variável nunca é exportada). `python3 -m unittest tests.test_jarvis_forge_gh_token`: 7 testes, OK. Shellcheck e suíte: CI do head, abaixo.

- ci: 545a4f036c0d51422b422ece87a0ad99264aeab5 verde
`gh pr checks 1590` no run 50359814303 (headSha 545a4f03): suíte 10/10, instalação, mutação das specs do diff, catraca (conferência) e verificações longas em pass; pendente só `bateria (espera parecer)`.
