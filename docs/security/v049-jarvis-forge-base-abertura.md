---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-forge-base-abertura
commit: 331b6768053a0dfecea6265b343f5aa6628a7539
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049 (PR 1633, COPIA-LEVE-DISCO P0, E1.3187)

Escopo: `git diff e21105d0..331b6768` (`scripts/jarvis-forge`, `bin/forge-testes`, o fragmento do changelog, `tests/test_jarvis_forge_base_abertura.py`, `tests/test_jarvis_forge_limpeza.py` e as duas specs de mutante). Ataques antes do código: `docs/kanban/ataques-copia-leve-l6a-2112.md`, seção P0 (P0.1 a P0.8), citados pelo ID.

## Gatilhos
Gatilhos: execução fora do sandbox no atalho, git fora do sandbox.

## Ataques do P0 (evidência e teste)
- P0.1 ferramenta errada: fechado. Só `"$vigente/bin/forge-copia"` (`scripts/jarvis-forge:175`); sem execução na vigente, avisa e não roda nada (`:177-180`), inclusive no `--dev`. Testes: `test_abertura_roda_so_a_forge_copia_da_vigente_isolada_no_forge`, `test_dev_com_vigente_roda_a_da_vigente`, `test_dev_sem_vigente_avisa_e_nao_roda_nada`, `test_forge_copia_da_vigente_sem_execucao_nao_roda_e_avisa` (a falsa do `~/Forge` e a do `PATH` nunca gravam).
- P0.2 sem `-I`: fechado. `python3 -I` (`:187`); o teste põe `forge_disco.py` no cwd, no `~/Forge/bin` e no `PYTHONPATH`, mais um `sitecustomize.py`, e confere `isolado=1`, `disco=vigente` e o marcador ausente.
- P0.3 repositório errado: fechado. `cd "$HOME/Forge"` no subshell (`:187`); o teste roda de um cwd que não é git e confere o cwd recebido pela ferramenta. A URL segue pela lista positiva da `forge-copia` (código da vigente, sem mudança aqui).
- P0.4 pendura ou falha: fechado. `timeout 120` e `|| rc=$?` (`:173`, `:187`), entrada `</dev/null`, aviso de uma linha por rc 0, 124 e outro (`:189-195`). Testes: teto, falha, registro vazio, registro que não se escreve; as specs de mutante do PR passam no CI.
- P0.5 desligar: fechado. `FORGE_BASE` validado em `:62-66`, antes do `--limpar` e do `--atualizar-vigente`. Testes: `test_forge_base_0_desliga`, `test_forge_base_invalido_recusa_antes_de_abrir`.
- P0.6 fora de hora: fechado. Só dentro do bloco `FORGE_ABERTURA_FEITA` vazio e com `! sessao_aberta` (`:397`); `--limpar` e `--atualizar-vigente` saem antes (`:198-224`). Testes: `test_com_tmux_roda_uma_vez`, `test_reentrada_e_sessao_aberta_nao_rodam`, `test_limpar_e_atualizar_vigente_nao_rodam`.
- P0.7 registro por link (recomendado no ataque): fechado. `umask 077` e recusa de `$registro` link (`:183-186`). A janela entre o `-L` e o `>` não tem caminho realista: a pasta de estado fica fora do `allowWrite` do sandbox. Testes: `test_registro_que_e_link_nao_e_escrito`, `test_registro_existente_e_reescrito_so_do_dono`.
- P0.8 origin trocado (informativo): sem mudança; coberto pelo C1 na `forge-copia`.

Escrita nova fora da cópia: só o registro fixo `base-na-abertura-forge.log` na pasta de estado do dono, com modo só do dono, e a base de objetos que é a função da `forge-copia base`; a mesma forma do C4 (`scripts/jarvis`). Nenhum caminho novo de escrita a partir do sandbox.

## Sondas

## Detalhe dos achados
Sem achado. Suíte: CI do head `331b6768` verde (suíte 1 a 10, bateria, catraca, mutação das duas specs, instalação de ponta a ponta), fora `bateria (espera parecer)`, que espera os pareceres. Rodado aqui: `tests.test_jarvis_forge_base_abertura` (17 testes, OK) e `shellcheck scripts/jarvis-forge` (rc 0).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum novo. Ferramentas: `shellcheck` (rc 0). Faltaram no ambiente: `gitleaks`, `zizmor`, `actionlint` (o PR não toca workflow nem traz segredo; os passos de segredo do CI passaram).
