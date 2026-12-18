---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-worktree-remove-segue-link
commit: 7dc23113179e4c6cfb07193f69c7b98d5a8376bd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049, WORKTREE-REMOVE-SEGUE-LINK (PR 1591, E1.2840, primeira rodada)

Diff inteiro contra a `develop` (base 573b5309), 5 commits, 12 arquivos. Conferido contra o A13 da seção 7 de `docs/security/ameacas/v049-copia-apaga-ao-enviar.md`.

## Achados

- A1 (recomendado) bin/forge-copia:1026 · Com o git fora, esta releitura no .lixo é a única segunda barreira da worktree, e nenhum teste do PR escreve na worktree entre a conferência e a troca de nome (o teste a5 só cobre clone). A sonda S2 mostra que ela segura hoje; vale fixá-la num teste de worktree.
- A2 (recomendado) bin/forge-copia:1038 · Se o rmtree da worktree passa e a remoção da administração falha, o laço imprime "fica 'w1': não consegui apagar", mas a worktree já saiu e a administração fica órfã até o prune do forge-fechar. Diga isso na mensagem.

## Sondas

## Parecer

**Aprovado.**

**A13.** A mitigação pedida está implementada em `remover` (`bin/forge-copia:1006-1040`):
- a worktree vai ao `.lixo` por troca de nome pelos fds, é conferida de novo lá e sai por `shutil.rmtree(novo, dir_fd=lixo)`;
- o `<id>` da administração é lido do `.git` da cópia antes da troca de nome e conferido: o `dirname` é `<comum>/worktrees`, e o `gitdir` dela, aberto sem seguir link, aponta para `<real>/.git`;
- a administração sai depois, por rmtree pelo fd de `<comum>/worktrees`, aberto com `O_NOFOLLOW`;
- não sobra `git worktree remove` nem `prune` no caminho do `varrer --apagar`.

Os três testes que o A13 pede (T15a, b e c) estão em `tests/test_forge_copia_worktree_link.py`, com mais quatro trocas por link na janela. Rodei o módulo novo e o `test_j11` no head: 8 testes, OK. Com o `bin/forge-copia` da base 573b5309, os 7 testes novos caem (7 failures).

O `git worktree remove` do modo `limpar` (`bin/forge-copia:670`) e os do `forge-fechar` ficaram de fora. O A13 os põe fora do corte: o do fechar vira cartão. O comentário do módulo na linha 40 fala do `limpar` e segue correto.

**Afrouxamento real: sim.** A retirada de `test_nunca_force_no_worktree_remove` é afrouxamento real, além da troca de teste. Antes, o `git worktree remove` sem `--force` fazia o próprio status e recusava a worktree suja. Era uma barreira independente da `conferida`. Agora a worktree só tem a `conferida`, duas vezes: antes da troca de nome e no `.lixo`. Um defeito nela vale para as duas.

- A sonda S1 reproduz o teste retirado no head: worktree com arquivo novo e a `sujeira` trocada por uma que nada acha. A saída foi `apagada 'w1'`, rc 0, e o arquivo sumiu. Na base, o git recusava.
- O clone sempre teve só essa proteção. Ela segura a escrita na janela também na worktree (sonda S2: `mudou no rename e voltou ao nome 'w1'`, arquivo intacto).

O afrouxamento é o que o A13 manda: a barreira antiga era a própria superfície que cruza o sandbox. Ele está declarado no título (`[afrouxa-regra: ...]`), com o motivo no corpo, e o rótulo foi pedido ao dono. A decisão do rótulo é do dono, pela catraca, e não bloqueia este review.

Sondas executadas (scripts em `v049-review` no scratchpad da sessão, `python3 -I`, ambiente limpo). Nenhuma prova bloqueante, por isso ficam fora do bloco `## Sondas`:
- S1: worktree `w1` com arquivo `nao-enviado`, `--apagar` com `sujeira` cega. Espera: fica (base). Obtido no head: `apagada 'w1'`, arquivo ausente. O clone no mesmo cenário dá o mesmo `apagada`.
- S2: worktree limpa, escrita `escrito-no-meio` no `os.rename` para o `.lixo`. Espera: volta ao nome. Obtido: `fica 'w1': ... mudou no rename e voltou ao nome 'w1'`, arquivo presente.

**Mutantes.**
- `tests/mutantes/v049-worktree-remove-segue-link.json` tem uma linha por guarda nova (o `if` do dirname, o `except`, a comparação do gitdir, o `if ident is None`, o `if worktree` antes e depois e os dois `O_NOFOLLOW`).
- Os aposentados guardavam linhas que não existem mais: os do worktree remove, do comum no ambiente e do registro da worktree. As duas isenções dizem para onde a guarda foi.
- O realinhamento da guarda "o .lixo abre sem seguir link" em `v049-copia-varrer-apagar.json` corrige um mutante que sobrevivia já na base, porque mutava a pasta das cópias.
- A mutação das seis specs do diff está verde no CI do head.

**Demais pontos.**
- Tamanho: `bin/forge-copia` +55 −12 com docstrings, um comportamento, dentro do H1.
- Commits em Conventional Commits, em português.
- Mapas de `bin/forge-testes` e `tests/test_testes_tocados.py` atualizados, e há fragmento em `changelog.d/`.
- O `docs/engineering/praticas.md` não tem regra "decidida por" que alcance o diff.
- O `gitdir` relativo (`worktree.useRelativePaths`) não passa na conferência e a worktree fica. É o lado seguro.
- `docs/qa/v049-copia-varrer-apagar.md:30` cita o teste retirado, mas é parecer histórico e fica.

- ci: 7dc23113179e4c6cfb07193f69c7b98d5a8376bd verde
