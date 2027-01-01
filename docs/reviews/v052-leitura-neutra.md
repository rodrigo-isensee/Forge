---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-leitura-neutra
commit: 6d795d3cc6da339184f77b4e20e50d736807dc29
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, a leitura da cópia não obedece à config gravada depois da conferência (E900.1283, volta 1 do PR 2026)

## Parecer
**Aprovado.** A cópia esparsa suja volta a ser vista, o arquivo de atributos da cópia volta a valer e só o par `worktree list` dispensa o zeramento dos filtros. Os achados A1 e A2 da rodada anterior deste review fecharam. Nenhum achado novo.

afrouxamento real: não. As três chaves novas são dado, não programa, e fazem a leitura responder como o git sem proteção. A dispensa do `worktree` ficou mais estreita: antes valia para o subcomando inteiro. Com o arquivo de atributos apontando para filtro e `textconv` da cópia, nenhum programa dela rodou.

- ci: 6d795d3cc6da339184f77b4e20e50d736807dc29 verde

Run 52835302264: suíte em 10 partes, instalação e mutação das cinco specs do diff verdes. Run 52835345735: conferência da catraca verde. `bateria` espera o parecer e `catraca` espera o rótulo.

### Delta lido
`111dd90d8e8e8bbec81abe02da313e11a5b93728..6d795d3cc6da339184f77b4e20e50d736807dc29`: `bin/forge-check`, `bin/forge_git.py`, `tests/test_leitura_neutra.py` e as specs `v052-leitura-neutra-2.json` e `v052-leitura-neutra-3.json`. Os três pareceres no intervalo não são código.

### Os achados anteriores
- **A1, fechado:** `GIT_LISTAGEM` isenta só `worktree list` (`bin/forge-check:667` e `:705`). O teste do `worktree add` prova que o filtro da cópia não roda por ali e que roda no git cru.
- **A2, fechado:** `attributesfile` entrou na lista (`bin/forge-check:654`). Comparei com o git cru o caminho com `~`, o relativo, o inexistente, o vazio e a chave sem valor, da raiz e de uma subpasta: respostas iguais nos dez casos.

### O que mais foi conferido
- **Cópia esparsa:** os testes cobrem o recorte sem cone, com cone e com índice esparso. Sondei também a worktree ligada esparsa com a principal inteira, e o recorte desligado na config da worktree: `status` igual ao do git cru nos dois.
- **Dica do reftable:** com worktree ligada, `git refs migrate --ref-format=files` falha; depois do `git worktree remove`, passa e a leitura seguinte responde. A mensagem segue em uma linha.
- **Mutantes:** `forge-mutante --cobertura` no delta dá a condição mudada como coberta (LN-M27 e LN-M34). LN-M31 a LN-M33 cobrem as três chaves. A execução é a do CI.
- **Testes:** `tests/test_leitura_neutra.py` com 31 testes verdes no head. A suíte inteira e a mutação não rodaram aqui.
- **Fora desta conferência:** o efeito das opções `core.*` dentro de submódulo, já registrado pelo QA como recomendado, não foi sondado de novo com as chaves novas.
