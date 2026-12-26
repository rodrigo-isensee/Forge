---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-run
commit: 389e4629c66be680300a9c82d55cd2dd21756cea
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049, os registros de `.forge/run/` não seguram a cópia terminada (PR 1824, E1.4047)

## Parecer
Aprovado, sem achado aberto. O A5 fechou, e clone e worktree limpos seguem saindo. Quem revisou não escreveu o código.

**Delta lido:** de 8451a40f4e02bccdaf5bbfb0c030c13d8452cbff a 389e4629c66be680300a9c82d55cd2dd21756cea, em `bin/forge-copia`, nos testes, nas specs de mutantes e no fragmento.

Sondei o `limpar` do commit anterior e o de agora, sem o privilégio que ignora a permissão, em cópias com os seis registros:

| Cópia | Commit anterior | Agora |
|---|---|---|
| link sem alvo em `.git/hooks/pre-commit` (A5) | fica, e a tela diz "arquivo sem leitura" e "devolva a permissão" | fica, e a tela diz "link sem alvo" e "apague o link ou refaça o alvo" |
| a mesma, com o link apagado como a tela manda | sai | sai |
| link com alvo que abre, no mesmo lugar | sai | sai |
| arquivo comum do `.git` sem leitura | fica, "devolva a permissão" | igual |
| clone limpo e worktree limpa | saem | saem |
| clone com worktree ligada de `gitdir` vazio ou ausente | **apagado** | fica, "registro de worktree ligada" |

Com o `varrer --apagar` de agora, o clone limpo e a worktree limpa também saíram, e os clones de `gitdir` vazio e ausente ficaram.

**Efeito nas cópias reais.** Rodei só a parte nova, em leitura, nas 69 cópias de `~/.forge-contrib/wt`, todas clones. A varredura não segurou nenhuma. A guarda de `worktrees` pegou uma, a `base`, que o `git worktree list` já segura por ter worktrees ligadas de verdade. Tempo: 1,77 s no total, 0,10 s na mais lenta.

**Leitura do código.** A guarda nova lê a pasta `worktrees` direto do git do clone, sem depender do `worktree list`, e repete a forma da guarda de `modules`. A administração de uma worktree não tem essa pasta, por isso a guarda não prende a worktree limpa. A varredura agora cobre também essa administração, que a rodada anterior deixou como não verificada. O veredito sobre o A3 e o A4 da segurança é dela.

**Testes.** Verdes na minha cópia: os 7 de `WorktreeLigadaCalada`, os de `GitAninhado` e o `test_s2_submodulo_depois_da_leitura_do_indice`. No CI deste commit passaram os quatro jobs de mutação, um por spec `tests/mutantes/v049-copia-solta-run*.json`, inclusive a nova. Dois mutantes antigos, os da chamada da varredura e do percurso do `.git`, tiveram só o trecho atualizado; a guarda e o teste são os mesmos.

**Tamanho.** No PR inteiro, 71 adições e 13 remoções em `bin/forge-copia`, o único arquivo de código: 84 linhas, dentro do limite de 150.

**Afrouxamento.** O rótulo `afrouxa-regra` espera as três revisões. Guardar e conferir a saída do `varrer --seco` novo segue como condição da instalação, não deste merge.

- ci: 389e4629c66be680300a9c82d55cd2dd21756cea verde
