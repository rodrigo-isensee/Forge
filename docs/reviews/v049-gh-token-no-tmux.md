---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-gh-token-no-tmux
commit: 53b68cf3412a41d8867f452de8992a09220fc34f
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2834, JARVIS-FORGE-GH-TOKEN-NO-TMUX, PR 1590)

Revalidação, só o delta `545a4f03..53b68cf3` (voltas 1 e 2). Delta lido pelo `forge-check parecer delta docs/reviews/v049-gh-token-no-tmux.md`: no domínio `README.md`, `changelog.d/v049-gh-token-no-tmux.md`, `scripts/jarvis-forge`, `tests/mutantes/v049-gh-token-no-tmux.json`, `tests/test_jarvis_forge_gh_token.py`; os três pareceres do delta ficam fora do domínio.

## Achados
- A4 (bloqueante) scripts/jarvis-forge:393 · O aviso de descarte só sai com --sem-tmux. No modo padrão o token_herdado de :21 fica na 1.ª passada, que faz exec tmux em :367; a reentrada vem do ambiente do servidor sem GH_TOKEN e não avisa. README:37 e changelog prometem o aviso. Ver S1.

## Sondas
- S1 · GhTokenNoTmux.rodar(GH_TOKEN="VALOR-DO-TERMINAL-1"), modo padrão com o tmux falso da suíte · espera: stderr com "ignorei o GH_TOKEN do ambiente" · obtido: rc 0, claude com a sentinela, stderr sem o aviso (com --sem-tmux o aviso sai)

## Parecer
Reprovado por A4. A volta fecha A1 a A3 deste review: o `|| gh_token=""` de :398 e o `[ -n "$repo" ]` de :407 têm mutante declarado em `tests/mutantes/v049-gh-token-no-tmux.json` e teste do ramo de falha, o repo é conferido antes do `gh api` (:407), e a ajuda (:17) e o README dizem que o token do terminal é descartado. Também fecha o A1 da QA (saneação do login, com teste de escape) e o A2 da segurança (pausa de 3 s com `[ -t 2 ]` em :419, teste com pty).

O A1 da segurança só fica fechado no `--sem-tmux`. No modo padrão (`jarvis-forge` sem opção, fora do tmux), quem exporta o `GH_TOKEN` no terminal é justamente o caso do achado, e a 1.ª passada calcula `token_herdado=1` em :21, faz `unset` e `exec tmux` (:367) sem avisar. O servidor tmux recém-criado herda o ambiente já sem o token, e na reentrada `token_herdado` volta a 0. O texto novo do README:37 ("descarta o `GH_TOKEN` do terminal (avisa numa linha)") e o fragmento do changelog descrevem um comportamento que o caminho principal não tem. O teste `test_gh_token_herdado_descartado_avisa_sem_o_valor` só roda `--sem-tmux` e por isso fica verde.

Sugestão, ao autor: emita o aviso na 1.ª passada, dentro do bloco `FORGE_ABERTURA_FEITA` (antes de :362, e some ao `avisou_defasagem` para a pausa já existente), ou passe só o sinal de presença `FORGE_TOKEN_HERDADO=1` no `env` do argv do tmux, nunca o valor. Faça um teste no modo padrão (sem `--sem-tmux`) que afirme o aviso, com mutante na guarda escolhida.

Fora do A4, o delta está correto: cada uma das oito guardas de `tests/mutantes/v049-gh-token-no-tmux.json` tem um teste de comportamento, o job de mutação dessa spec ficou verde, e o falso `GIT_SEM_ORIGEM` só responde vazio depois do `gh auth token`, o que não afrouxa os outros casos. O `sleep` falso só registra. Rodei aqui `python3 -m unittest tests.test_jarvis_forge_gh_token`, com ambiente limpo: 12 testes, OK.

Afrouxamento real: não. A spec nova só acrescenta mutantes, e a spec `v049-limpeza-jarvis-forge.json` não muda no delta.

Tamanho (H1): cerca de 17 linhas de código no delta, dentro do teto. Commits: três, em Conventional Commits em português.

- ci: 53b68cf3412a41d8867f452de8992a09220fc34f verde
`gh pr checks 1590` no run 50368663659 (head 53b68cf3): suíte 10/10, instalação, mutação das duas specs do diff, catraca (conferência) e verificações longas em pass. Pendente só `bateria (espera parecer)`.
