---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-sobra-de-submodulo
commit: 15f7b60cfae57234cbf7cc1447f6af242ca8826e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, limpeza que segura a cópia com sobra de submódulo (E900.273, PR 1774)

## Achados
- A1 (recomendado) tests/mutantes/v052-limpar-sobra-de-submodulo.json:86 · a spec tem 9 mutantes, e a prática do time abre um segundo arquivo acima de 8 (a ferramenta aceita até 16). Sugestão: na próxima mudança desta spec, levar o excedente para o arquivo `-2`.
- A2 (recomendado) bin/forge-copia:1200 · o critério de reversão do PR manda reverter o commit se as cópias acumularem, o que tira a proteção junto. Sugestão: trocar por conferir e apagar à mão, ou separar a sobra sem trabalho próprio em outro item.

## Sondas

## Parecer
**Aprovado.** O código faz o que a etapa pede, com 19 adições e 2 remoções em `bin/forge-copia`. Os dois achados são de organização e de texto do PR; nenhum devolve o item.

- ci: 15f7b60cfae57234cbf7cc1447f6af242ca8826e verde

**afrouxamento real: não.** Comparado com a develop `e79e0c23af716ad157ead53ebe6d71e070d24712`, a `sujeira` ganha dois motivos para a cópia ficar (a sobra e a pasta do git que não se lê), e nenhuma recusa saiu.

1. **A recusa vale com e sem sombra, em clone e worktree?** Sim. Ela fica fora do `if not sombra:` (`bin/forge-copia:1200-1212`), e os dois caminhos chegam à `sujeira`: o `avaliar` e o `apagar`, sem sombra, e a `conferida`, com ela. A pasta vem do `git rev-parse --absolute-git-dir` com o mesmo prefixo de git da chamada; por isso, na worktree, é a pasta dela, não a do principal. Um principal com `modules` própria não segura a worktree limpa (sonda). Provas: `test_r1_commit_local_na_sobra_fica` e `test_r5_stash_na_sobra_fica` sem sombra, `test_sobra_de_submodulo_entregue_fica` com sombra, todos com clone e worktree.
2. **O `--ignore-submodules=dirty` muda alguma decisão antiga?** Nos casos medidos, não. Comparei a base e o head no `varrer --seco` e no `limpar`, em clone e worktree, com o submódulo no índice em seis estados: limpo, editado, com arquivo novo, com commit novo, e o editado e o commit novo com `ignore = all` no `.gitmodules`. A cópia fica em todos, nos dois lados. Muda só o motivo impresso: na edição e no arquivo novo, passa a ser o do gitlink no índice, mais preciso. A cópia limpa segue saindo.
3. **As âncoras dos dois mutantes antigos ainda provam o mesmo?** Sim. Em `tests/mutantes/v049-copia-varrer-apagar-4.json` e `tests/mutantes/v049-copia-apaga-ao-enviar-8.json`, só o `de` mudou. A troca aplicada na base e no head dá a mesma linha de `status`; o `de` ocorre uma vez no código, e o `para` e os testes são iguais. Os jobs de mutação das duas specs passaram no head.

**Guardas e testes.** Cada ramo novo tem mutante declarado e teste do comportamento: sobra, link, pasta vazia, ausente, ilegível e falha do `git rev-parse`. O job de mutação da spec nova passou no head. A pasta ilegível e a falha do git são simuladas, como o PR declara.

**Provas locais.** 15 testes do diff e vizinhos de submódulo: `OK`. Sonda em repositórios temporários: 9 casos, em clone e worktree, na base e no head. A sobra sem o `deinit` fica no head no `limpar`, o que a base não fazia. Suíte e mutação: lidas no CI do commit revisado, sem rodar aqui.

**Limite.** Submódulo dentro de submódulo não foi medido; por leitura, a pasta não vazia já segura.
