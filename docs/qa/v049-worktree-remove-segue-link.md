---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-worktree-remove-segue-link
commit: 7dc23113179e4c6cfb07193f69c7b98d5a8376bd
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049 worktree remove segue link (E1.2841, PR 1591, primeira rodada)

Diff inteiro contra a develop (base 573b5309bf60): `bin/forge-copia` (a worktree sai por troca de nome e rmtree pelo fd; a administração `<comum>/worktrees/<id>` sai depois, pelo fd; nunca `git worktree remove` nem `prune`), `tests/test_forge_copia_worktree_link.py` novo, specs de mutantes, `bin/forge-testes`. Alvo: ataque A13 da seção 7 de `docs/security/ameacas/v049-copia-apaga-ao-enviar.md`. Afrouxamento real: não (a guarda sai do git e vai para fds; os mutantes e o teste que saem pertencem ao `worktree remove` que deixou de existir, e o `test_j11` muda de "apagada" para "volta ao nome", mais restritivo).

- ci: 7dc23113179e4c6cfb07193f69c7b98d5a8376bd verde

Leitura do `gh pr checks 1591` no head: tudo verde (suíte 10 partes, passos, pareceres, python 3.14, instalação, mutação das 6 specs do diff, teto de pulados), fora `bateria (espera parecer)`, `catraca` e `catraca (espera rótulo)`, que esperam o parecer ou o rótulo. A suíte inteira não foi rerrodada.

## Achados
- A1 (bloqueante) bin/forge-copia:1000 · A13: `rmtree(ident, dir_fd=pasta)` trocado por rmtree pelo caminho passa nos 7 testes e nos mutantes declarados; link posto depois da abertura apagaria o `<id>` do alvo. Mutante sobrevivente bloqueia; teste que o mata no relatório.
- A2 (recomendado) bin/forge-copia:1036 · `shutil.rmtree(novo, dir_fd=lixo)` (linha anterior ao diff, peça da M13 do A13) trocada por `rmtree(dentro)` pelo caminho sobrevive ao T15b: só a troca do `.lixo` por link depois do `mesma()` a distinguiria. Sem teste dessa janela; não bloqueia, vira cartão.

## Critério → teste → resultado
A especificação do pedido é o modelo de ameaças; o critério é o T15 do A13.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| T15a: o modo nunca chama `worktree remove` nem `prune` | `test_t15a_nenhum_git_worktree_remove_nem_prune` (grava o argv do `ler`; copia e administração somem) | git que apaga pelo caminho | passou; vermelho na base |
| T15b: subpasta vira link para sentinela durante o rmtree | `test_t15b_link_trocado_durante_o_rmtree_nao_apaga_o_alvo` | subpasta trocada por link na janela | passou; vermelho na base |
| T15c: administração sai só se o gitdir aponta para a cópia | `test_t15c_administracao_sai_so_quando_aponta_para_a_copia` (w1 sai, w2 suja fica, w3 com gitdir de outro fica) | administração de outra cópia | passou; vermelho na base |
| M13: `<comum>/worktrees/<id>` trocada por link | `test_administracao_trocada_por_link_nao_e_seguida`, `test_worktrees_trocada_por_link_na_remocao_nao_apaga_o_alvo` | link na pasta de administração, antes da leitura e antes da remoção | passou; vermelho na base |
| M13: gitdir da administração como link | `test_gitdir_da_administracao_trocado_por_link_fica` | arquivo trocado por link | passou; vermelho na base |
| M13: `.git` da cópia aponta para fora de `<comum>/worktrees` | `test_git_da_worktree_fora_de_worktrees_fica` | `dirname` fora do comum | passou; vermelho na base |
| M13: fd e não caminho depois da abertura (rmtree da administração) | nenhum | link trocado depois de aberta a pasta | **sem teste** (A1) |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_forge_copia_worktree_link` 7 testes provam por asserção, nenhum cai no HEAD. Saída: `vermelho: base=573b5309bf60 head=7dc23113179e módulos=test_forge_copia_worktree_link (restrito por --modulos)`; `revertidos à base: bin/forge-copia, bin/forge-testes, changelog.d/v049-worktree-remove-segue-link.md`; `contagem: prova (asserção)=7`.
- Mutantes declarados: `bin/forge-mutante tests/mutantes/v049-worktree-remove-segue-link.json`, 8 mortos, nenhum sobrevivente (o `--cobertura --base origin/develop` lista as guardas do diff como cobertas ou isentas com motivo).
- Mutantes meus, sobre as guardas do diff e a janela do fd: a releitura no `.lixo` com a cópia tratada como clone morreu; o rmtree da administração pelo caminho sobreviveu (A1); o rmtree da cópia pelo caminho sobreviveu (A2).
- Prova do A1: teste meu, fora do PR (`rmtree` trocado por função que, no meio, renomeia `<comum>/worktrees` e põe link para outra pasta com `w1/segredo`): passa no head, falha com `rmtree(os.path.join(comum, "worktrees", ident))` (`FileNotFoundError` em `segredo`). Entra como commit de teste do autor.
- Sem rerrodar a suíte; `test_forge_copia_varrer` e `test_forge_copia_worktree_link` cobertos pelo CI do head.
- Observação sem achado: a administração é conferida pelo `gitdir` dela, arquivo gravável pelo sandbox no principal; um agente hostil pode apontar o `.git` da própria cópia para a administração de outra worktree se alterar também o gitdir dela. O dano é a pasta de administração, não dado, e o hostil já controla o que declara de si. Fica para a segurança, não é achado do QA.
