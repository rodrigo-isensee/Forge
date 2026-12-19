---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-worktree-remove-segue-link
commit: 6ae944c1fdc23eac0a42743e588a433eca28264f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049-worktree-remove-segue-link (E1.2902, PR 1591, segunda rodada)

Volta por delta desde o parecer anterior (commit 7dc23113, publicado em 4ba29319) e o QA reprovado de 179aba5e. `forge-check parecer delta` deu `7dc23113..6ae944c1`, sem o que veio da develop: no domínio, `bin/forge-copia` (o relançamento em `tirar_administracao`) e `bin/forge-testes` (só a linha que veio do merge). Fora do domínio: o teste `tests/test_forge_copia_worktree_link.py` (três testes novos) e a spec `tests/mutantes/v049-worktree-remove-segue-link-2.json`. O merge `f41f7bbe` está limpo: `git diff 1f4a971 6ae944c1 -- bin/` mostra só `bin/forge-copia` e as linhas do mapa deste PR em `bin/forge-testes`.

## Gatilhos
Gatilhos: controle do Forge que apaga pasta fora do sandbox (`varrer --apagar`), ataque A13 de `docs/security/ameacas/v049-copia-apaga-ao-enviar.md` (M13, T15).

## Delta lido
- **Relançamento da administração órfã** (`bin/forge-copia:995-1006`): o `os.open` de `<comum>/worktrees` (`:999`) e o `rmtree` por fd (`:1001`) agora estão dentro de um `try`. O `except OSError` (`:1004`) relança o erro como OSError com o mesmo errno e o texto "a worktree já saiu, mas a administração ... ficou órfã" (`:1005`). Isso não abre falha: o erro continua subindo até o `varrer` (`:1078-1079`), que segue em "não consegui apagar" com rc 1. Nenhum caminho novo apaga nada, e o OSError do `open` de `worktrees` trocada por link (ELOOP) também cai ali, sem seguir o link. A função só é chamada depois do `rmtree` da worktree (`:1040`), então o texto bate com o estado. O `<id>` na mensagem é o `basename` conferido em `administracao` (`:981-992`). Sondei o caso do `<id>` trocado por link: o rmtree por fd recusa com errno `None`, o relançamento dá `OSError` e o alvo fica intacto. O texto sai `[Errno None] ...: None`, defeito só de redação, que vai ao tech-lead como cartão e não é achado de segurança.
- **Guardas contra troca por link entre a conferência e o rmtree, agora fixadas por teste:**
  - `<comum>/worktrees` trocada por link depois de aberta pelo fd (`test_worktrees_trocada_por_link_depois_de_aberta_nao_apaga_o_alvo`, `tests/test_forge_copia_worktree_link.py:158`): o rmtree por fd apaga a pasta real, e o `<id>` homônimo do alvo fica. Mata o mutante do rmtree pelo caminho em `:1001`, o A1 do QA.
  - `.lixo` trocado por link depois do `mesma()` (`:172`): mata o mutante do rmtree pelo caminho em `:1040`, o A2 do QA.
  - Escrita na worktree entre a conferência e a troca de nome (`:191`): a releitura no `.lixo` (`:1030`) a devolve ao nome com o arquivo, e a administração fica. Mata o mutante que zera o motivo, o A1 do review.
  - A asserção nova em `:117` cobre o relançamento e a worktree já apagada.

  Os quatro mutantes estão em `tests/mutantes/v049-worktree-remove-segue-link-2.json`.

Afrouxamento real: não. Nenhuma guarda sai nem fica mais fraca. O delta só acrescenta texto ao erro, que continua subindo, e testes e mutantes que fixam o M13.

## Achados anteriores
O parecer anterior não trouxe achado. Os achados do QA (A1 e A2, de 179aba5e) e do review (A1 e A2) que tocam o M13 estão fechados pelos testes e pelos mutantes acima. Fora do corte, e mantido como cartão ao tech-lead (não é achado deste PR): o `forge-copia limpar` e o `forge-fechar` ainda removem a worktree com `git worktree remove`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 6ae944c1 (run 50418437965, `headSha` igual, `completed success`) verde: suíte 1 a 10, bateria (passos, pareceres, python, verificações longas), instalação, mutação das sete specs do diff (entre elas a `-2`), teto de pulados e árvore já provada. Pendentes ou vermelhos só `bateria (espera parecer)` e `catraca`, que esperam o parecer e o rótulo.
- ci: 6ae944c1fdc23eac0a42743e588a433eca28264f verde

Ferramentas: leitura estática do delta. Rodei `tests.test_forge_copia_worktree_link` no 6ae944c1 (10 testes, OK) e a sonda local do relançamento sobre o `<id>` trocado por link, no scratchpad. Sem varredura de segredo nem de dependência: o delta não traz nenhum dos dois.
