---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ambiente-caminhos-do-isolamento
commit: 70fd6881fce8f0735b703649b02aea97f6503cb7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048, defeito AMBIENTE-CAMINHOS-DO-ISOLAMENTO, volta 1 (E14.1418)

Revalidação só do delta (H3): `forge-check parecer delta docs/reviews/v048-ambiente-caminhos-do-isolamento.md`, intervalo `8d7a5d71..70fd6881`, lidos no domínio: `changelog.d/v048-ambiente-caminhos-do-isolamento.md`, `scripts/jarvis`, `scripts/jarvis-forge`, `scripts/preparar-estacao.sh`, as duas specs de `tests/mutantes/`, `tests/test_isolamento_caminhos.py`, `tests/test_preparar_estacao.py`. Commits do delta: `d4f84a02` fix (A1 e A2 da segurança), `7cc06345` refactor (o corte), `70fd6881` test.

## Achados
- A1 (recomendado) scripts/preparar-estacao.sh:559 · a costura de teste `FORGE_MONTAGENS` vale também em produção: com ela no ambiente, a conferência de ponto de montagem lê outro arquivo e a prova pode dar verde falso. Limite a costura ao bwrap emulado ou documente o risco.
- A2 (recomendado) scripts/preparar-estacao.sh:559 · caminho que já é ponto de montagem fora do isolamento (volume do container) e está vazio passa sem o bwrap esconder, pois o `--ro-bind / /` herda a montagem; conferir a última linha do mountinfo para o caminho fecharia esse resto.
- A3 (recomendado) tests/mutantes/v048-ambiente-caminhos-do-isolamento.json:1 · 12 mutantes num arquivo só; a regra pede `-2.json` depois de 8 (M9 a M12 iriam para lá).

## Sondas

## Parecer
Aprovado. O delta faz o que a volta pediu e nada afrouxa:
- A1 da rodada anterior (H1): cortado. Contra a base `351dd093`, a branch só toca `scripts/preparar-estacao.sh` (+148/-2, dentro do teto); `scripts/jarvis`, `scripts/jarvis-forge` e `tests/test_isolamento_caminhos.py` voltam ao estado da `develop`, e a abertura sai para a branch `-abertura`. `forge-check pr v048 --previo` não acusa mais tamanho.
- A1 da segurança: `dentro_do_home` só aceita `$HOME/*`; atalho para `/workspaces` (área persistente, onde o agente grava) vira conflito sem criar nada, com teste e mutante M12 que morre. O aperto `go-rwx` passa a valer só sob o home; fora dele a escolha certa é não mexer.
- A2 da segurança: dentro do bwrap, cada caminho precisa aparecer como ponto de montagem em `/proc/self/mountinfo` (campo 5, com o escape de espaço); pasta vazia com bwrap que não esconde dá vermelho (teste novo, M11 morre). O bwrap emulado dos testes passou a registrar as montagens, o que mantém os verdes legítimos.
- Proteção: nenhum settings nem a lista de leitura negada mudou; as pastas seguem escondidas dos agentes. O que mudou só estreita a criação (home apenas) e endurece a prova.

Os três achados acima são resto, não regressão; viram cartão depois do merge. O bloqueante do QA (guarda da linha 499 sem mutante) é do domínio dele e não é repetido aqui.

Ferramentas (citadas, não refeitas pela leitura):
- testes do item: `python3 -m unittest tests.test_preparar_estacao`: 25 testes, OK.
- mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v048-ambiente-caminhos-do-isolamento.json`: M1 a M12, todos `morreu`, rc 0.
- `shellcheck scripts/preparar-estacao.sh`: sem aviso.
- ci: 70fd6881fce8f0735b703649b02aea97f6503cb7 verde
- run do CI: 46931565527, `completed success` no head revisado; os commits seguintes, `e7706870` e `6096519f`, só tocam `docs/security/` e `docs/qa/`.

Commits: Conventional Commits em português, um fix, um refactor e um test coerentes; o fragmento de `changelog.d/` agora diz o que o código faz (só o home é seguido).
