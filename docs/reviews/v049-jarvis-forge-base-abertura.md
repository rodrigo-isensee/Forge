---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-forge-base-abertura
commit: 331b6768053a0dfecea6265b343f5aa6628a7539
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049, PR 1633 (P0 da cópia leve L6a: o jarvis-forge abre com a base certa)

Etapa E1.3185, 1.ª rodada, head `331b6768`, base `e21105d0`. Diff lido inteiro: `scripts/jarvis-forge`, `bin/forge-testes`, `tests/test_jarvis_forge_base_abertura.py`, `tests/test_jarvis_forge_limpeza.py`, as duas specs de `tests/mutantes/` e o fragmento de `changelog.d/`.

## Achados
- A1 (recomendado) tests/test_jarvis_forge_base_abertura.py:236 · teste de ausência sem prova de alcance: não afirma o rc nem a linha final de --limpar e --atualizar-vigente; se o script sair antes por outro motivo, passa vazio. Sondado: hoje chegam aos ramos (rc 1 e rc 0); afirmar o rc e a última linha do stderr.

## Parecer
Aprovado. O PR faz o que o P0 de `docs/kanban/desenho-copia-leve-2112.md` pede, nem mais nem menos.

- **Base certa (P0.1 a P0.3):** `atualizar_base` roda só a `"$vigente/bin/forge-copia"`, num `python3 -I`, a partir do `~/Forge` (subshell com `cd`), sob `timeout 120`, com `</dev/null`; é a forma do C4 de `scripts/jarvis`, com o `cd` e o registro próprio (`base-na-abertura-forge.log`) que o Forge pede. No `--dev` sem vigente avisa e nada roda; a do `~/Forge` e a do PATH nunca rodam (o teste põe as duas falsas e o `forge_disco.py`/`sitecustomize.py` marcadores no cwd e no PYTHONPATH).
- **Falha e teto (P0.4):** `|| rc=$?` sob `set -euo pipefail`; rc 0, 124 e o resto dão uma linha com os segundos, e a sessão abre com o rc do claude. Registro não escrito e registro vazio são ditos de modo distinto (o A1 do PR 1556 herdado).
- **Desligar (P0.5):** `FORGE_BASE` validada junto de `FORGE_LIMPEZA`, antes de qualquer efeito; fora de 0/1 recusa com rc 2 (testados `2`, `abc`, `01`, `-1`).
- **Hora certa (P0.6):** chamada uma vez, no bloco de abertura, depois do `atualizar_plugin`, só com `! sessao_aberta`; `--limpar` e `--atualizar-vigente` saem antes. A reentrada do tmux não repassa `FORGE_BASE` e não precisa: a base só roda no processo de fora.
- **Registro (P0.7):** `umask 077` e recusa de registro que é link, com o alvo intacto no teste.
- **FORGE_BASE=0 no teste de limpeza:** correto; isola o `tests/test_jarvis_forge_limpeza.py` da base, como o teste novo liga `FORGE_LIMPEZA=0`.
- **Mapa do `bin/forge-testes`:** o teste novo entra na linha de `scripts/(jarvis|jarvis-forge|instalar-atalho\.sh)`; o `--listar` pede a suíte completa porque o diff toca o mapa, e o CI a rodou.
- **Tamanho e corte (H1):** 35 linhas em `scripts/jarvis-forge` e 1 no mapa, um comportamento; dois commits Conventional em português, um por arquivo de código. Dentro do teto.
- **Guardas:** cada linha de guarda tem mutante nas duas specs de `tests/mutantes/` (FORGE_BASE inválido, FORGE_BASE=0, ferramenta ausente, registro link, `|| rc=$?`, registro não escrito, sessão aberta, `-I`, `timeout`, `umask`, `cd`, ramo do 124), cada um com teste de comportamento do ramo de falha; os subprocessos limpam o ambiente (`FORGE_`, `XDG_`, `GH_`, `PYTHONPATH`, `SANDBOX_RUNTIME`, `TMUX`, `GIT_*`).
- **Ferramentas citadas, sem refazer:** `shellcheck scripts/jarvis-forge` sem saída (rc 0); mutação do CI no head: `mutação (specs do diff)` verde nas duas specs. Testes afetados à mão no head: `python3 -m unittest tests.test_jarvis_forge_base_abertura tests.test_jarvis_forge_limpeza`, 41 testes, OK.
- **Corpo do PR:** a linha `Rótulo:` ficou com o texto do modelo; preencha com "sem afrouxamento real (catraca)" ao marcar pronto (a catraca já passou).

- ci: 331b6768053a0dfecea6265b343f5aa6628a7539 verde
gh pr checks 1633 no head: tudo concluído e verde (suíte 10/10, instalação, mutação, catraca, bateria dos passos e das verificações longas); pendente só `bateria (espera parecer)`.
