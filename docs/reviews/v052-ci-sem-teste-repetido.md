---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-ci-sem-teste-repetido
commit: f727c2269cea54839f508c284f82a42514be58e1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, E900.1204 (PR 2015, revalidação)

## Parecer
**Aprovado.** Os dois bloqueantes da rodada anterior (E900.1164, reprovado sobre `492ff411752b3061b42b15e591baacd6240a0b1e`) fecharam, e o delta não trouxe achado novo.

Delta lido: `206c7e1a47484ef38ab25d66d86ba110d1653b29..f727c2269cea54839f508c284f82a42514be58e1`, 7 arquivos. Entre o código revisado antes e o começo do delta só entraram pareceres.

**Os dois defeitos, com as mesmas sondas da rodada anterior.** Rodei o passo `arvore` extraído do `ci.yml`, com git real e `gh` falso com um run por head, no começo e no fim do delta:

| Caso | Antes (206c7e1a4) | Agora (f727c2269) |
|---|---|---|
| Controle: código verde, parecer verde, novo parecer | `provada=true` | `provada=true` |
| A1: código verde, parecer com a parte 3 vermelha, novo parecer | `provada=true` | `provada=false` |
| A2: `merge -s ours` da develop com a suíte vermelha, parecer | `provada=true` | `provada=false` |
| A2: `merge -s ours` e parecer no mesmo envio | `provada=true` | `provada=false` |

- **A1, vermelho no meio: fechado.** Achado o verde, o passo lê todas as rodadas dos heads mais novos do PR. Falha, prazo ou cancelamento em parte da suíte ou no teto derruba aquele verde; resposta de erro ou cortada também.
- **A2, conteúdo do merge de teste: fechado.** O passo compara a árvore dos dois merges sobre a mesma develop, que é o que a suíte testa.

**A escolha do `git merge-tree`: correta, e melhor que a base comum que sugeri.** Ela compara o próprio conteúdo, não um indício dele. Conferi contra uma rodada real: para este head e a develop `6cfa03ff0`, o comando dá a árvore `7b572f0d45c4ed31c4153b039962b89cd073c0d4`, a mesma que o run 52804844974 selou como testada. Conflito e erro no cálculo, de qualquer dos dois merges, rodam a suíte, e resposta cortada na conferência dos vermelhos também; há teste de cada um.

**Guardas:** 16 mutantes novos em `tests/mutantes/v052-ci-sem-teste-repetido-2.json`, um por guarda mudada, com a mutação das quatro specs verde no CI do head.

**O que o autor diz que afrouxa:** confirmo os dois pontos, agora descritos no PR.
- Rodada aberta com a suíte toda verde vale. Risco: outro job daquela rodada, fora da suíte, ainda pode falhar depois; a suíte em si já terminou, e o check exigido do envio atual segue obrigatório.
- A prova pode vir de até 10 commits atrás. Risco: se a rodada de um parecer do meio ainda não terminou, uma falha instável que ela venha a mostrar não segura este envio; o conteúdo é o mesmo que já passou.

Nos dois casos, o conteúdo testado e a develop são os mesmos, fora os pareceres. Não encontrei caminho em que código não testado passe como testado.

afrouxamento real: sim. Rodada ainda aberta passa a valer com a suíte toda verde, e a prova pode vir de até 10 commits atrás; os dois são aceitáveis, porque o conteúdo do merge de teste é o mesmo e um vermelho já conhecido faz a suíte rodar. O PR precisa do rótulo.

Prova: `tests.test_ci_workflow`, 91 testes, OK. A espera de até 20 min só foi vista com `gh` e `sleep` falsos, como o autor declara; o critério de reversão do PR cobre esse ponto.

- ci: f727c2269cea54839f508c284f82a42514be58e1 verde
