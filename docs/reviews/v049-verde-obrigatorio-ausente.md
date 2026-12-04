---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-verde-obrigatorio-ausente
commit: 3fe1081142bd36237c9db83a85c2c6d3c9677858
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049, regras da develop não lidas contam como falha em checks_exigidos (PR #1189, E1.242)

Li o diff `ad87d623..3fe10811` (8 arquivos, 3 commits no topo) e os três chamadores de `checks_ruins` em `bin/forge-check`: `checks_do_head` (forge-check pr), `ci_verde_no_head` (parecer) e `prova_do_ci` (G3-ENTREGA-PELO-CI da entrega).

- ci: 3fe1081142bd36237c9db83a85c2c6d3c9677858 verde

`gh pr checks 1189` no head `3fe10811`: todos os jobs em pass, `instalação (python 3.14)` (e2e) incluso, e as 10 partes da suíte também. Ficam fora `catraca`, `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo. Os `skipping` são os jobs de push na develop.

## O que foi conferido
1. **Faz o que o cartão pede.** `checks_exigidos` devolve `(pares, falha)`. O ruleset só conta como lido se vier como lista JSON na forma, com contextos em texto. A proteção clássica conta como lida com `contexts` em lista, ou com `message` (o 404 `Branch not protected`). Outra mensagem só avisa no stderr, como manda a D-a. Sem rede, teto, corpo fora da forma ou destino fora da forma, a leitura vira `falha`. O `checks_ruins` põe a falha em `ruins`, então os três chamadores reprovam sem mudar nada neles. A falha não tem nome de check, e o `fora` da entrega não a esconde (A7). O piso `CHECKS_EXIGIDOS_DO_FORGE` continua conferido junto da falha.
2. **Entradas e saída.** O destino passa pela forma `[A-Za-z0-9._/-]` antes da API, e por `nome_seguro` na mensagem. Stderr do gh e `message` saem por `sem_controle` e com teto de tamanho. Os chamadores juntam `ruins` com `sem_controle`.
3. **Testes.** São testes de comportamento para A1 a A7, sem nenhum que leia a fonte. Os `gh` falsos casam o comando exato (checklist 12): tupla inteira em `test_forge_check_pr`, `"$1 $2"` literal no falso de `test_selo_e_entrega`. O 404 da proteção imita o gh real: corpo no stdout, stderr e rc 1. As expectativas antigas mudaram para o lado estrito: o 404 do ruleset e o destino fora da forma agora reprovam. Os fakes que antes devolviam lista passam a devolver `(lista, None)`. `python3 -m unittest tests.test_forge_check_pr.ChecksDoHead tests.test_forge_check_pr.RegrasNaoLidasNaEntregaENoParecer`: 30 testes OK.
4. **Guardas e mutantes.** São 9 linhas de guarda mudadas e 2 de motivo, com um mutante por linha em `v049-verde-obrigatorio-ausente.json` (8) e em `-2.json` (3). Rodei com 1 processo e a carga abaixo de 8: M1 a M11 morreram. O M1 realinhado da `v0481-g3-parte2.json` (`*pares, *mais`) também morreu.
5. **Tamanho (H1).** `bin/forge-check` +32 −13, docstring incluída, abaixo de 150. Um comportamento só.
6. **Regras.** `R-CUSTO`: as mesmas duas leituras REST grátis, sem run novo. `R-NEUTRO`: nada de projeto. Fragmento em `changelog.d/` presente. Commits em Conventional Commits em português.

## Achados
- A1 (recomendado) bin/forge-check:1654 · O ruleset é lido sem per_page nem --paginate (o padrão é 30). Uma branch com mais de 30 regras ativas perderia, calada, a required_status_checks da página 2. Já era assim antes do item; vira cartão: paginar ou recusar a página cheia.

## Parecer
**Aprovado** no head `3fe1081142bd36237c9db83a85c2c6d3c9677858`. A leitura das regras falha fechada nos três caminhos (pr, entrega e parecer), com teste de comportamento para cada ataque. Os 12 mutantes declarados morreram, e o CI do head está verde. O único achado é recomendado, anterior ao item, e vira cartão depois do merge.
