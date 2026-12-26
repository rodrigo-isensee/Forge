---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-teste-release-sem-git-herdado
commit: 18b3616c9a42b118b3b1e9684388cf65b54aebd3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052 · teste da checagem de release sem o repositório herdado (PR 1753, E900.152)

- ci: 18b3616c9a42b118b3b1e9684388cf65b54aebd3 verde

## Respostas
1. **Lugar certo e ponto único: sim.** O defeito é do teste: `Comportamento.roda` era a única chamada do arquivo que lia o git sem ambiente próprio. O conserto usa `sem_manutencao()`, de `tests/ambiente_git.py`, o mesmo do `git()` da classe. O `conferir-release.py` fica como está.
2. **O teste novo prova o conserto: sim.** Numa cópia de rascunho, com o `env=` retirado só de `roda`, `DentroDeUmHook` falhou: o processo filho rodou 7 testes, com 2 falhas. Uma delas mostra `versão base: 0.0.0` no lugar de `0.1.0`, ou seja, a base foi procurada no repositório herdado, que é o motivo descrito no PR. Com o conserto, os 8 testes das duas classes passam. O processo filho é necessário, porque o ambiente herdado é lido na carga do módulo. A contagem exige só ao menos um teste, sem número fixo.
3. **Desvio aceitável: sim.** O `forge-mutante` recusa mutar arquivo de teste (`bin/forge-mutante:561`), e o PR não muda código de controle. A sonda do item 2 faz o papel do mutante, e o PR explica o desvio.
4. **Corpo e fragmento: dizem o que muda.** A medida do PR (2 falhas antes, 0 depois) foi reproduzida aqui.

afrouxamento real: não. Comparado com a develop, nenhuma asserção saiu ou ficou mais fraca, nenhum script nem regra mudou, e há um teste a mais.

## Parecer
Aprovado, sem achados. A mudança é mínima, tem um comportamento só e fica dentro do escopo.
