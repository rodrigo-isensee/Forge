---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-sem-objeto-trocado
commit: 1f8d3d4aced987dc3edbad7dbff0ba4a785fb555
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, PR 2120 (E900.1951, parecer da E900.1958)

## Achados
- A1 (recomendado) bin/forge_pareceres.py:755 · Só `OSError` vira `Recusa`. Com a instalação incompleta (sem `forge_disco.py`) ou o `forge-copia` com erro de sintaxe, sai rastro do Python, sem dizer o que fazer (reproduzido); nada é gravado. Capture também `ImportError` e `SyntaxError`, como o `copia_sugerida` do `forge-check`.

## Parecer
Aprovado. O conserto faz o que a E900.1951 pede: a aprovação não sai de cópia com objeto substituto ou enxerto, nem quando não dá para ler se há algum. Um comportamento só, com 22 linhas de código.

afrouxamento real: não. Nenhuma recusa sai, e a conferência nova vem antes do `git fsck`, que segue igual. Os testes de `Integra` só mudaram de classe de base.

### Os pontos do brief
- **Regra reusada:** o código chama `historico_trocado` do `bin/forge-copia`, sem cópia dela. Só a recusa pela `GIT_GRAFT_FILE` é decidida aqui, porque a leitura roda sem as `GIT_*` herdadas e a regra não a veria.
- **Módulo carregado:** sempre o vizinho do próprio `forge_pareceres.py`, pelo caminho resolvido; nem a pasta atual nem a cópia revisada entram na escolha.
- **Mensagem:** uma só para objeto substituto, enxerto, variável e leitura que falha, com o que olhar e o que fazer em seguida; diz que sem /proc a leitura falha sempre. Falta o caso do A1.
- **Parecer que reprova:** segue sem a conferência, que só roda nos vereditos de aprovação; há teste.
- **Fluxo comum:** o clone do `forge-copia` passa, inclusive a partir de uma subpasta e com outras `GIT_*` no ambiente.

### O que conferi
- `tests.test_publicar_copia_integra`: 18 testes verdes, sem publicar nada.
- Sondas em repositórios de brinquedo: limpo, empacotado, worktree e troca desfeita passam; troca e enxerto recusam, também vistos da worktree.
- Custo nesta cópia: cerca de 0,02 s por conferência.
- Registro do job de mutação do CI: M1 a M6 morreram. O M4 morreu por erro do teste, que passa sem o mutante.
- CI do head: suíte, mutação, instalação e conferência da catraca verdes.
- Não verificado: uma máquina de verdade sem /proc; o teste simula a falta dele.

- ci: 1f8d3d4aced987dc3edbad7dbff0ba4a785fb555 verde
