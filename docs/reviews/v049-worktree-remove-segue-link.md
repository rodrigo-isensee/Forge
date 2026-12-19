---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-worktree-remove-segue-link
commit: 6ae944c1fdc23eac0a42743e588a433eca28264f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049, WORKTREE-REMOVE-SEGUE-LINK (PR 1591, E1.2900, revalidação)

Parecer anterior: aprovado sobre `7dc2311` (commit do parecer `ae275f4`), com A1 e A2 recomendados. Esta rodada lê só o delta.

## Sondas

## Parecer

**Aprovado.**

**O delta lido** (`forge-check parecer delta docs/reviews/v049-worktree-remove-segue-link.md`, intervalo `7dc2311..6ae944c`, sem o que veio da develop):
- `bin/forge-copia` 997-1006 (`tirar_administracao`);
- `bin/forge-testes` 182-184 (resolução do conflito do merge `f41f7bb`);
- `tests/mutantes/v049-worktree-remove-segue-link-2.json` (novo);
- `tests/test_forge_copia_worktree_link.py` 129-130 e 142-205.

O resto da branch ficou como lido na rodada anterior. O critério é o mesmo, sem `critério mudou:`.

**A1 do review anterior, resolvido.** O teste `test_escrita_na_worktree_entre_a_conferencia_e_o_rename_volta_ao_nome` (`tests/test_forge_copia_worktree_link.py:191`) fixa o que a sonda S2 da rodada anterior provava. Ele escreve na worktree no `os.rename` para o `.lixo` e exige `voltou ao nome 'w1'`, com o arquivo e a administração presentes. Um mutante em `tests/mutantes/v049-worktree-remove-segue-link-2.json` cega a releitura no `.lixo` (`bin/forge-copia:1030`) e aponta para esse teste.

**A2 do review anterior, resolvido.** `tirar_administracao` (`bin/forge-copia:997-1006`) envolve a abertura e o rmtree da administração e sobe o `OSError` com o texto "a worktree já saiu, mas a administração `<comum>/worktrees/<id>` ficou órfã até o prune do forge-fechar". O errno original se mantém e a causa segue encadeada. A linha `fica 'w1': não consegui apagar (...)` do `varrer` passa a trazer esse texto. O teste da linha 117 confere a frase e confere também que a worktree sumiu. O mutante que troca o `except OSError` da linha 1004 por outra classe está declarado no mesmo arquivo de specs. O comportamento não muda: só a mensagem.

**Achados do QA no delta**, lidos para conferir o código, sem tomar o lugar do aceite do QA:
- `test_worktrees_trocada_por_link_depois_de_aberta_nao_apaga_o_alvo` (linha 158) cobre o rmtree da administração pelo fd (`bin/forge-copia:1001`);
- `test_lixo_trocado_por_link_depois_de_conferido_nao_apaga_o_alvo` (linha 172) cobre o rmtree da worktree pelo fd do `.lixo` (`bin/forge-copia:1040`);
- nos dois, a troca por link acontece dentro do `shutil.rmtree` falso, antes de chamar o original, com a pasta já aberta pelo fd. O mutante "pelo caminho" de cada um está declarado na spec `-2`.

**Conflito resolvido em `bin/forge-testes`.** O `--remerge-diff` do `f41f7bb` mostra a união dos dois lados na tupla `FORGE_CHECK`:
- `test_hist_parecer_sha_nao_commit` e `test_pareceres_status_replay`, da develop;
- `test_forge_copia_worktree_link`, da branch.

Nada se perdeu e nada entrou além disso. O mapa de `bin/forge-copia` (linha 242) segue com o módulo novo.

**Afrouxamento real: sim.** O PR continua com o mesmo afrouxamento da rodada anterior: sai o `git worktree remove` sem `--force` como barreira independente da `conferida`. O motivo e o título `[afrouxa-regra: ...]` seguem iguais, e o rótulo continua sendo decisão do dono pela catraca. O delta não afrouxa nada: só soma testes, mutantes e uma mensagem.

**Verificação.**
- `bin/forge-testes tests/test_forge_copia_worktree_link.py` no head: 10 testes, OK.
- A mutação local não rodou porque o semáforo da máquina recusou: load acima do teto, nada executado. Cito o CI do head: `mutação (specs do diff)` verde para `v049-worktree-remove-segue-link.json` e `v049-worktree-remove-segue-link-2.json`.
- Tamanho do delta em `bin/forge-copia`: +9 −5. Commits em Conventional Commits, em português.

- ci: 6ae944c1fdc23eac0a42743e588a433eca28264f verde
