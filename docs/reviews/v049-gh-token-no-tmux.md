---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-gh-token-no-tmux
commit: d5c8291028f5e8bb14a9dbd86ed7e9bdb63d53a8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2897, JARVIS-FORGE-GH-TOKEN-NO-TMUX, PR 1590)

Revalidação, só o delta `53b68cf3..d5c82910` (volta 3, E1.2895). Li o delta com `forge-check parecer delta docs/reviews/v049-gh-token-no-tmux.md`. No domínio: `bin/forge-testes`, `scripts/jarvis-forge`, `tests/mutantes/v049-gh-token-no-tmux.json`, `tests/mutantes/v049-limpeza-jarvis-forge-2.json` e `tests/test_jarvis_forge_gh_token.py`. Do `bin/forge-testes`, o diff contra a `develop` só põe `test_jarvis_forge_gh_token` no `FORGE_CHECK` e no mapa de `scripts/jarvis-forge`. O resto do que o delta mostra veio do merge da `develop` (0cd59241), sem conflito nesse arquivo.

## Achados
- A5 (recomendado) scripts/jarvis-forge:24 · Guarda nova (`[ -n FORGE_ABERTURA_FEITA ] && [ FORGE_TOKEN_HERDADO = 1 ]`) sem mutante declarado em tests/mutantes/v049-gh-token-no-tmux.json, que cobre só a linha 373. O teste novo já mata as duas trocas (S2 e S3): basta declará-las na spec.

## Sondas
- S1 · GhTokenNoTmux.rodar(GH_TOKEN="VALOR-DO-TERMINAL-1"), modo padrão com o tmux falso da suíte · espera: stderr com "ignorei o GH_TOKEN do ambiente" · obtido: o aviso sai, rc 0, sem o valor no stdout, no stderr ou no argv do tmux (test_gh_token_herdado_descartado_avisa_no_modo_padrao_com_tmux OK)
- S2 · linha 24 sem `[ -n "${FORGE_ABERTURA_FEITA:-}" ] &&` · espera: teste novo falha · obtido: FAILED (failures=1)
- S3 · linha 24 com `[ "${FORGE_TOKEN_HERDADO:-}" = 1 ] && token_herdado=1` trocado por `true` · espera: teste novo falha · obtido: FAILED (failures=1)

## Parecer
Aprovado. O A4 está fechado. A 1.ª passada leva ao tmux só o sinal `FORGE_TOKEN_HERDADO=0|1` no `env` do argv (:373), nunca o valor. A reentrada só aceita esse sinal com `FORGE_ABERTURA_FEITA` (:24) e o apaga em seguida (:25). O aviso de :396 passa a sair também no modo padrão, que era o caso do A1 da segurança, e o README:37 e o changelog agora descrevem o que o código faz. O teste novo cobre três coisas: o aviso com o tmux, a ausência do valor no argv do tmux e o sinal solto, sem reentrada, que não vale (a última asserção). Falsificar `FORGE_ABERTURA_FEITA` à mão só produz um aviso a mais, sem efeito no token.

O mutante novo de `tests/mutantes/v049-gh-token-no-tmux.json`, que tira o sinal do argv do tmux (:373), está declarado, e o job de mutação dessa spec ficou verde. Em `tests/mutantes/v049-limpeza-jarvis-forge-2.json`, o mutante do repasse de `FORGE_LIMPEZA` só alinhou o texto `de`/`para` ao argv novo. A troca continua tirando `FORGE_LIMPEZA` e é morta pelo mesmo teste.

Rodei aqui, com o ambiente limpo, `python3 -m unittest tests.test_jarvis_forge_gh_token`: 13 testes, OK. Rodei também as sondas S2 e S3 numa cópia no scratchpad. A troca do `unset FORGE_TOKEN_HERDADO` de :25 sobrevive, mas essa linha não é guarda: o valor que fica no ambiente é 0 ou 1, sem segredo.

Afrouxamento real: não. A spec `v049-gh-token-no-tmux.json` só ganha um mutante, e a `v049-limpeza-jarvis-forge-2.json` mantém a mesma troca e o mesmo teste.

Tamanho (H1): 4 linhas de código no delta, dentro do teto. Commits: dois do autor, em Conventional Commits em português, e o merge da `develop`.

- ci: d5c8291028f5e8bb14a9dbd86ed7e9bdb63d53a8 verde
`gh pr checks 1590` no run 50417540510 (head d5c82910): suíte 10/10, instalação, mutação das três specs do diff, catraca (conferência) e verificações longas em pass. Pendente só `bateria (espera parecer)`.
