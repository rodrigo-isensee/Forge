---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-forge-init-link-2
commit: cce448f570de63b6360b082aba1dca2b688da619
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049, destino e exclude no forge-init (PR 1843, E1.4140)

## Parecer
Aprovado, sem achados.

- ci: cce448f570de63b6360b082aba1dca2b688da619 verde

**A recusa vem antes de qualquer escrita?** Sim. A do destino (`bin/forge-init:50`) é a primeira conferência depois de resolver a pasta. A do `exclude` (`bin/forge-init:215`) fica no bloco das recusas de link, antes do primeiro `mkdir` e da primeira gravação. Os testes conferem que a pasta pessoal, o projeto e o alvo do link ficam como estavam. Na raiz do sistema, o teste confere só o código de saída e a mensagem, de propósito, para não arriscar gravar nela.

**A mensagem diz o que fazer?** Sim, nas duas: entrar na pasta do projeto, ou trocar o link por um arquivo comum, e rodar de novo. As duas citam o caminho e saem com código 2.

**É coerente com o `forge adotar`?** Sim. A função `recusa` de `bin/forge-adotar` já barra a pasta pessoal e a raiz com a mesma orientação. O `forge-init` compara a pasta real, então atalho e barra final no `HOME` não escapam.

**O uso legítimo continua?** Sim. O módulo de teste cobre projeto dentro da pasta pessoal, subpasta, atalho fora de repositório, ambiente sem `HOME`, worktree e pasta `.git/info` por link. Sondei à parte o que ele não cobre: `HOME` vazio e `HOME` inexistente instalam; `HOME` com barra final e `exclude` por link pendente são recusados sem gravar nada. Passa a ser recusado quem usa a própria pasta pessoal como projeto, o que o PR declara, e quem mantém o `exclude` por link e pede `--sem-versionar`.

**afrouxamento real: não.** O diff só acrescenta duas recusas. O caminho do `exclude` mudou de origem, mas aponta para o mesmo arquivo, também em worktree. Nenhuma regra, trava ou teste da fábrica sai ou enfraquece, e a catraca passou sem rótulo.

**Código.** Um comportamento, 11 linhas somadas e 1 tirada no `bin/forge-init`. O caminho do `exclude` é calculado uma vez, na conferência, e reaproveitado na gravação, sob a mesma condição.

**Testes.** Rodei `tests.test_forge_init_destino`: 15 testes, OK. A suíte e a mutação da spec do diff são as do CI, verdes neste commit; li o resultado dos checks, não o log da mutação.
