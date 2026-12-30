---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-leitura-neutra
commit: 111dd90d8e8e8bbec81abe02da313e11a5b93728
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052 E900.1256, PR 2026 (leitura neutra da cópia)

Lido: o diff inteiro de `8a868fa30419639c5442d002aaf29ddb0b61013c` a `111dd90d8e8e8bbec81abe02da313e11a5b93728` (11 arquivos) e quem chama o `git()` em `bin/`, `hooks/` e `scripts/`.

- ci: 111dd90d8e8e8bbec81abe02da313e11a5b93728 verde

Fora do verde ficam só `bateria`, que espera o parecer, e `catraca`, que espera o rótulo do dono.

Gatilhos: controles do Forge (`bin/forge-check`, `bin/forge_git.py`, usados pelos hooks)

afrouxamento real: sim, até o A1 ser corrigido. A conferência de cópia limpa deixa de acusar uma mudança que a develop acusa, e a entrega pode ser aceita sobre outra árvore. Corrigido o A1, resta só o A2, sem efeito no código de hoje.

## Achados
- A1 (bloqueante) bin/forge-check:654 · `core.sparseCheckout` fica fora das chaves entregues por opção: na cópia esparsa, o arquivo fora do recorte, presente e mudado, some do `status` e do `diff`, e a cópia suja sai como limpa. A develop acusa. Correção: somar `sparsecheckout` e `sparsecheckoutcone` à lista `core[.](...)`.
- A2 (recomendado) bin/forge-check:666 · não explorável: a dispensa vale para todo `worktree`, e o comentário diz que só o `list` é seguro. Ninguém chama outro por aqui hoje; um `worktree add` futuro perderia o zeramento dos filtros que a develop dá. Correção: teste que só aceite `worktree list` nos chamadores do `git()`.

## Sondas
- S1 · cópia com `git sparse-checkout set --cone e`; depois `d/g`, fora do recorte, é recriado com outro conteúdo; `estado_da_worktree` nela · espera: reprova, "com mudança fora do commit" (develop; o git cru dá `M d/g`) · obtido: "limpa", sem reprovar

## Detalhe dos achados
**A1, severidade média, esforço P, dono `tech-lead`.**
- **Causa.** O git só volta a olhar o arquivo fora do recorte que está no disco quando sabe que a cópia é esparsa. Essa chave vem da config da cópia, que o `Espelho` esvazia (`bin/forge_git.py`, `_montar`), e ela não está entre as que seguem por opção (`bin/forge-check:654`).
- **Prova.** S1 repetida com recorte sem cone, com cone e com índice esparso: nos três, a develop reprova e este head diz "limpa". A cópia esparsa sem mudança sai limpa nos dois.
- **Quem é atingido.** Todo consumidor do `status` da pasta: a conferência da entrega (`bin/forge-check:13692`), a cópia já criada (`bin/forge-check:12512`), a do patch (`bin/forge_patch.py:79`) e o vigia (`hooks/vigia.py:494`).
- **Caminho.** Um autor com cópia esparsa entrega com mudança fora do commit, por engano ou de propósito, e a prova roda sobre outra árvore. Não é o único jeito de esconder mudança: a marca posta à mão no índice já o faz na develop, e no git cru. Bloqueia por ser regressão provada numa conferência, e pelo critério de reversão do próprio PR (cópia comum que responde diferente do git sem proteção).
- **Correção mínima, experimentada em cópia descartável.** A lista `core[.](...)` inteira fica: `filemode`, `ignorecase`, `symlinks`, `precomposeunicode`, `autocrlf`, `eol`, `excludesfile`, `quotepath`, `sparsecheckout`, `sparsecheckoutcone`, `bare`, `repositoryformatversion`. Com ela, as três formas voltam a reprovar. Falta o teste do caso em `CopiaComum`, lendo pela ferramenta antes do git cru: o cru regrava o índice e esconde o defeito.

**A2, severidade baixa, esforço P, dono `tech-lead`.** Os dois chamadores são `worktree list` (`bin/forge-check:12204` e `:12471`), que não passa conteúdo por filtro. O `init` também não abre caminho: não extrai arquivo, e o modelo de pasta indicado na config da cópia não foi usado nem nela nem numa subpasta (conferido).

## O que foi conferido e está certo
- **Programa.** Dez tipos de chave que rodam programa, postos antes da leitura, depois dela, por inclusão e pela config de worktree, contra `status`, `diff` da pasta, `diff` entre refs e `merge-tree`: nenhum rodou neste head. Na develop, cinco rodavam em algum desses casos; o PR fecha todos.
- **Resultado.** `core.worktree`, `status.*`, `diff.*` e `merge.*` da cópia deixam de mudar a saída. Seguem mudando, como na develop e por decisão declarada no PR, `core.excludesFile` e `core.fileMode`; o driver de merge segue virando conflito, que falha fechado.
- **Submódulo.** Sem a opção que impede de abri-lo, o git o lê com a config dele, igual à develop. As leituras da pasta usam a opção, e os `diff` sem ela são entre commits.
- **Recusas.** Dono da pasta, formato desconhecido, repositório nu, sha256 e reftable: 128, com teste.
- **Pasta neutra.** Nasce só do dono e com nome aleatório; a queda para a temporária só ocorre por falta de permissão ou disco só de leitura.
- **Mutante declarado equivalente** (`tests/mutantes/v048-git-neutro-3.json`): confere; a leitura de rede regrava as duas variáveis (`bin/forge_pareceres.py:572`).
- **Limite C7.** Aceito pelo dono em 30/12 15:24 (item 15). O PR e o comentário de `GIT_ESPELHOS` declaram que a rede fica fora; a declaração por extenso cabe ao fechamento do cartão, como diz o aceite.

Teste do diff, rodado nesta cópia: `tests/test_leitura_neutra.py`, 27 testes, todos passaram. Suíte e mutação: as do CI.

## Riscos aceitos e ferramentas
Risco aceito: só o C7, pelo dono. Ferramentas: leitura do diff, sondas em repositórios descartáveis (git 2.53.0) comparadas com a develop, `gh pr checks` e o teste acima. Não conferido na prática: os ganchos definidos na config, que só o git 2.54 em diante roda.
