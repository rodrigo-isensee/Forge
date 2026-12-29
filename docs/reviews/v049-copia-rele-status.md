---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-rele-status
commit: c6c9927cb24e5ff0ad77868a5799291eb3451fee
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049, a cópia é relida depois da última consulta (PR 1833, E1.4105 e E1.4110)

## Sondas
- S1 · worktree, PR mesclado, 41 commits na branch, índice danificado a 20 do HEAD, `limpar` · espera: fica, como na develop · obtido: fica (no head anterior, apagada)
- S2 · a mesma worktree, `varrer --apagar` · espera: fica, como na develop · obtido: fica (no head anterior, apagada)
- S3 · clone criado de branch já existente no remoto, `limpar` e `varrer --apagar`, 5 tipos de dano em 5 posições · espera: nenhuma que a develop segura sai · obtido: nenhuma saiu

## Parecer
Aprovado. O bloqueante e o recomendado da primeira rodada fecharam, e o delta não trouxe achado novo. Quem revisou não escreveu o código.

- ci: c6c9927cb24e5ff0ad77868a5799291eb3451fee verde

**Delta lido.** De 3a0767bf até o commit deste parecer: um commit, com o `ler_nos_dois`, um teste novo e as specs de mutantes.

**A1, fechado.** Sem erro na primeira leitura, a segunda agora sempre roda, e o erro de qualquer uma segura a cópia. O caso que saía no head anterior volta a ficar, e com o índice íntegro a cópia terminada continua saindo. O teste novo cobre worktree, clone e clone de branch já existente. O mutante que volta a pular a segunda leitura está em `tests/mutantes/v049-copia-rele-status-2.json` e morre no CI.

**A2, fechado.** A tabela do PR agora diz que o rc do `log -g` passa de 128 a 0 com dano na entrada do próprio HEAD, e que o aviso do `status`, lido antes, segura a cópia.

**A soma das duas leituras repete linhas, e nenhum uso conta nem compara linha.**

| Uso do `ler_nos_dois` | O que lê |
|---|---|
| `head_do_pr_mesclado`, `merge-base` | só o rc |
| `fora_do_fechamento`, `merge-base` | só o rc |
| `sujeira`, `stash list` e `rev-list` | o rc e se a saída é vazia |
| `enviada`, `rev-list` | o rc e se a saída é vazia |

**Alguma cópia que a develop segura ainda sai? Não**, nem na leitura do código nem na sonda. A leitura do histórico com o índice, a mesma da develop, agora roda sempre que a leitura pelos objetos não deu erro, e esse erro já segura. O PR não precisa do rótulo de afrouxamento.

| Sonda, develop contra este PR, com o índice íntegro e danificado | Comparações | Passam a sair |
|---|---|---|
| `limpar` e `varrer --apagar`, PR mesclado; worktree, clone e clone de branch já existente | 180 | 0 |
| `varrer --enviadas --apagar`; worktree e clone, com o HEAD na ponta e atrás dela | 80 | 0 |

Nas duas sondas, as cópias com o índice íntegro saem nas duas versões.

**Não verificado.** O `varrer --entregues` se recusa a rodar no sandbox e ficou fora da sonda; ele usa as mesmas `sujeira` e `enviada`. O tempo do `varrer` não foi medido de novo: vale o do corpo do PR, 15% a mais, abaixo do limite de 20%.

**Testes.** Os 8 da classe `IndiceDeCommits`, onde está o teste novo, passaram na minha cópia. A suíte e a mutação são as do CI deste commit. Todo apagar foi em pasta descartável.
