---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-repo-no-parecer-delta
commit: 4b6c68d5ab4fda05f2271be5ca4849190e086d16
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (resolver_repo, F-2 parte 1, PR 1437)

Etapa E1.1859, brief v049-tech-lead-1001, head 4b6c68d5, base 506a8c88. Primeira rodada. Autor: E1.1727 e a volta E1.1818.

- ci: 4b6c68d5ab4fda05f2271be5ca4849190e086d16 verde

Contagem: 0 bloqueantes, 1 recomendado.

## Achados
- A1 (recomendado) bin/forge_repo_codigo.py:6 · a docstring promete rc 3 para repositório bare, e nenhum teste cobre esse caso. A sonda à mão deu rc 3 ('must be run in a work tree'). Sugestão: um teste com `git init --bare`.

## Parecer
Aprovado. O diff contra a `develop` atual traz só o item: `bin/forge_repo_codigo.py` (87 linhas), os testes, duas specs de mutante (13 mutantes, um por guarda), o fragmento do changelog e a linha no `docs/indice-forge.md`. O 4b6c68d5 é só a atualização da base.

- Antes de começar: `gh pr view 1437 --json headRefOid` deu 4b6c68d5, o Revisar-sha.
- Requisito (decisão do dono de 13/12, F-2 opção 1): a linha `Repositório de código: <caminho>` só conta no começo da linha (pode ser item de lista). O `--repo` vence a linha. Sem nenhum dos dois, o resultado é `não medido`, e o diretório atual não é usado por suposição (teste dentro do Forge). Caminho relativo, pedido que não se lê e linhas divergentes recusam com rc 2. Caminho que não é repositório git recusa com rc 3, inclusive com `GIT_DIR` herdado e sem git no PATH. O que o cartão manda deixar para a parte 2 (ligar ao `forge-check`) ficou de fora.
- Guardas: cada uma tem mutante declarado e teste do ramo de falha. Depois da volta E1.1818, `resolver` e `recusa` transformam a exceção solta em asserção, e o mutante morre pela asserção, não por erro. O teste de linha de comando limpa o ambiente e chama o Python com `-I`.
- Sondas à mão: o repositório bare dá rc 3. Uma pasta comum dentro de outro repositório dá a raiz desse repositório, que é o comportamento pedido para subpasta (teste `test_subpasta_do_repositorio_devolve_a_raiz`). A linha vazia dá rc 2.
- CI do head: as 10 partes da suíte, `bateria (python 3.14)`, verificações longas, passos, instalação, teto de pulados e catraca/conferência estão verdes. Só falta `bateria (suíte verde, falta parecer)`, que espera os pareceres. Não rodei a suíte local: a prova é o CI, pela decisão do dono de 13/12 15:56.
- Regras de leitura que alcançam o diff: nada a apontar. Só biblioteca padrão, nomes claros, erro tipado com rc e commits em Conventional Commits.
