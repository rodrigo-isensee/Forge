---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: 53f69a646735fdec0967ff7b32c9f64057ebe050
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: `git_lido` sem programa da config da cópia (PR 1689, E1.3580, volta 1)

## Achados
- A5 (recomendado) bin/forge_pareceres.py:414 · segue aberto da rodada anterior: o motivo do `fetch` se perde, e a Recusa diz só que o commit falta depois dele. Leve a 1.ª linha do stderr à Recusa ou declare a versão mínima do git. O corpo do PR o deixa para fatia própria

## Parecer
**Aprovado** no domínio do review: o bloqueante A1 está fechado e o delta não traz bloqueante novo. Este parecer não libera o merge sozinho: o da segurança (E1.3581) reprova o mesmo head por outra forma de apelido, `credential-<nome>`. Esse caso é dela e não foi rejulgado aqui. O conserto dele muda o código e pede revalidação deste parecer pelo delta.

**Afrouxamento real: não.** O delta só acrescenta restrição; nenhuma guarda saiu, nenhum teste perdeu asserção e `tests/config.json` não mudou.

## Revalidação
Delta lido, pelo `forge-check parecer delta`: `0200078bc868b7e1f9d37019f620f154bab58d2b..de975dffa7744773b9343b67c79189c6f4db197b`. De `53f69a646` a `de975dffa` só muda o parecer da segurança.

| Achado anterior | Estado | Prova |
|---|---|---|
| A1, apelido do transporte liberado | Resolvido | `alias.remote-<nome>=!false` pelo `-c`, para `file`, `ssh` e `https`. Os testes cobrem `<nome>::x` e `vcs`, no `ls-remote`, no `fetch` e na `lista_fechada`, com as duas formas do apelido |
| A2, transporte `none` | Resolvido | O mesmo conserto; o teste cobre o `remote show` e o `cat-file` do clone parcial sem a `GIT_NO_LAZY_FETCH` |
| A3, avisos a quem usa | Resolvido | O fragmento traz `http://`, `git://`, `core.sshCommand`, `credential.helper` e o ref local que pode estar velho, com o que fazer em cada caso |
| A4, `SSH_ASKPASS` do ambiente | Resolvido | Declarado no fragmento, uma das duas saídas que o achado dava |
| A5, motivo do `fetch` | Aberto, recomendado | Adiado no corpo do PR |

- **O `!` é necessário:** `false` sem ele seria outro subcomando do git, que a cópia também redefine. Há teste em cadeia e mutante para isso.
- **Os nomes cobrem a lista:** `file`, `ssh`, `https` e `none` são exatamente os valores da `GIT_ALLOW_PROTOCOL` no `git_lido`.
- **Mutantes:** um por nome e um para o `!`, na spec `tests/mutantes/v049-git-lido-sem-programa-da-copia-2.json`.

### O que foi conferido
- As classes `GitLidoSemProgramaDaCopia` e `ListaFechada`: 41 testes verdes, com o git 2.53.0.
- CI do `53f69a646`: suíte (10 partes), instalação e mutação das duas specs verdes. Fora do verde só o `catraca`, que espera o rótulo; a conferência dele falhou numa rodada e passou na mais nova.

### O que não foi conferido
- Uma sonda própria, fora dos testes do autor, foi recusada pelo hook (`R-REVIEW`, M10.1: executar o módulo de uma cópia de trabalho) e não rodou. A prova do A1 e do A2 aqui são os testes da branch, a mutação do CI e a leitura.
- O log da mutação não foi lido, só o resultado dos dois jobs.

- ci: 53f69a646735fdec0967ff7b32c9f64057ebe050 verde
