---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-worktree-remove-segue-link
commit: 7dc23113179e4c6cfb07193f69c7b98d5a8376bd
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049-worktree-remove-segue-link (E1.2842, PR 1591, primeira rodada)

Diff inteiro `573b5309..7dc23113` contra a develop: `bin/forge-copia` (`administracao`, `tirar_administracao` e o `remover` sem `git worktree remove`), `bin/forge-testes` (mapa), o teste novo `tests/test_forge_copia_worktree_link.py`, os ajustes em `tests/test_forge_copia_varrer.py` e `tests/test_testes_tocados.py`, as specs de `tests/mutantes/` e o fragmento do changelog. Sem workflow, dependência nem segredo.

## Gatilhos
Gatilhos: controle do Forge que apaga pasta fora do sandbox (`varrer --apagar` roda ao fechar a sessão, por `scripts/jarvis-forge:129-134` e `scripts/jarvis:171-175`), ataque A13 da seção 7 de `docs/security/ameacas/v049-copia-apaga-ao-enviar.md`.

## A13 no remover: fechado (M13, T15)
- **Worktree por troca de nome e rmtree pelo fd:** `bin/forge-copia:1020` move pelos fds, `:1023` confere de novo no `.lixo` com `worktree` verdadeiro (a sombra usa a administração certa), `:1036` apaga com `shutil.rmtree(novo, dir_fd=lixo)`, que não segue link. Nenhum `worktree remove` nem `prune` no modo: T15a (`test_t15a_nenhum_git_worktree_remove_nem_prune`, argv gravado). T15b (`test_t15b_link_trocado_durante_o_rmtree_nao_apaga_o_alvo`): `sub/` trocada por link no meio do rmtree, e a sentinela fica intacta.
- **Pasta de administração conferida pelo gitdir sem seguir link:** `:973-992` lê o `.git` da cópia com `O_NOFOLLOW`, exige `dirname == <comum>/worktrees`, abre `<comum>/worktrees` e `<id>` com `O_NOFOLLOW|O_DIRECTORY` e confere que o `gitdir` (também lido sem seguir link) aponta para `<real>/.git`. A remoção (`:995-1002`, chamada em `:1037-1038`) reabre `<comum>/worktrees` sem seguir link e apaga `<id>` com o rmtree por fd. Cobertura: T15c (`test_t15c_administracao_sai_so_quando_aponta_para_a_copia`) e os quatro testes de troca (administração, `gitdir`, `worktrees` e `.git` para fora). O `<id>` é `basename` de um `realpath`: não tem `/` nem `..`.
- **Sonda local (só leitura de efeito, scratchpad):** `<id>` trocado por link para uma pasta-alvo antes do `tirar_administracao`. O `shutil.rmtree("id1", dir_fd=fd)` desta estação levanta OSError, e o alvo fica intacto. O OSError sobe ao `varrer`, que dá "não consegui apagar" e rc 1. A cópia já saiu, e sobra só a administração órfã, sem perda.
- **`.git` da cópia forjado para a administração de outra worktree:** o atacante teria de gravar o `gitdir` da administração alheia apontando para a cópia dele. O sandbox só dá escrita nas administrações da própria sessão. Mesmo com essa escrita, o ganho é apagar o que ele já apaga direto. Sem caminho de ataque.

## Perda da barreira do git para worktree suja
O `git worktree remove` sem `--force` recusava worktree com mudança ou arquivo novo, e o teste `test_nunca_force_no_worktree_remove` saiu com ele. Quem barra agora é a `conferida` (`:938-951`), duas vezes: antes do rename (`:1011`) e no `.lixo` (`:1023`). Ela é mais estrita que o git: `sujeira` (`:583-604`) recusa também arquivo ignorado (o `worktree remove` apagava ignorados), commit fora da origem e gitlink 160000. O clone sempre teve só essa barreira. A worktree passa ao mesmo nível, com a releitura do A5 que antes não tinha. A camada que se perde protege contra defeito da `sujeira`, não contra atacante: quem suja a própria cópia só perde trabalho dele. A trava (`git worktree lock`) continua excluída na listagem (`:833`), mas o `remover` não a relê. Entre a listagem e a remoção, a `conferida` garante que nada não enviado sai. Sem caminho de ataque.

Afrouxamento real: não. Nenhuma regra nem guarda de segurança sai. Os mutantes aposentados são os do `git worktree remove`, que deixou de existir, e as guardas novas ganharam a spec `tests/mutantes/v049-worktree-remove-segue-link.json`. O registro do `--enviadas` passou a valer para os dois tipos, depois da conferência no `.lixo` (`:1027-1028`).

## Fora do corte (confirmado; cartão ao tech-lead, não é achado deste PR)
- **`forge-copia limpar` (`bin/forge-copia:670`) e `forge-fechar` (`bin/forge-fechar:1072`, `:2069`, `:2200`; `podar_orfaos` em `:861`):** confirmado, os dois ainda removem a worktree com `git worktree remove <caminho>`. Explorável sob condição. Quando um agente os roda no sandbox, o git apaga só o que o sandbox já grava, e não há cruzamento. O `forge-fechar` declara que também roda fora do sandbox (`bin/forge-fechar:146-147`, SEG-GIT-FORA-DO-SANDBOX). Nesse caso, ele chama o `forge-copia limpar` pelo `--limpar` (`:1203-1204`), e `:1077` e `:1100` mandam o dono rodar `git worktree remove <arvore>` "fora do sandbox". Se o dono rodar um dos dois enquanto um agente hostil troca uma subpasta da worktree por link, o git, fora do sandbox, apaga o alvo do link. É o mesmo caminho do A13, com gatilho do dono, uma vez por fechamento, em vez do laço periódico. Severidade média. Correção mínima: o `apagar` do `limpar` usa o `remover` por fd deste PR, e o pendente do fechar manda `forge-copia limpar` no lugar de `git worktree remove`. Esforço M. Dono: tech-lead.
- **`podar_orfaos` concorrente com o `varrer`:** o `git worktree prune` tira a administração da worktree que está no `.lixo`. O efeito é de disponibilidade (a worktree volta ao nome sem administração, com os arquivos intactos), sem cruzamento.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 7dc23113 (run 50371582995, `headSha` igual, conclusão success): suíte 1 a 10, bateria (passos, python, verificações longas), instalação, mutação das seis specs do diff, teto de pulados e árvore já provada, todos verdes. Pendentes ou vermelhos só `bateria (espera parecer)` e `catraca`, que esperam o parecer e o rótulo.
- ci: 7dc23113179e4c6cfb07193f69c7b98d5a8376bd verde

Ferramentas: leitura estática do diff e dos chamadores (`scripts/jarvis-forge`, `scripts/jarvis`, `bin/forge-fechar`). Rodei `tests.test_forge_copia_worktree_link` no 7dc23113 (7 testes OK) e a sonda local do rmtree por fd sobre `<id>` trocado por link. Sem varredura de segredo nem de dependência: o diff não traz nenhum dos dois.
