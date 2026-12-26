---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-rebase-sem-head-name
commit: 6707db3b35a8031e9e0bbee6209923c2f99d3f20
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, PR 1786 (E900.300, parecer da E900.350)

## Achados
- A1 (recomendado) bin/forge-enviar-pareceres:98 · `rebase-merge` vazia ao lado de um `rebase-apply` em curso: a recusa sugere `--quit`, e o git encerra o `rebase-apply`, que dava para continuar (reproduzido). Na develop saía `--continue`. Olhar `rebase-apply` primeiro, como o git faz.
- A2 (recomendado) bin/forge-enviar-pareceres:98 · pasta com `head-name` e sem `onto`: a recusa ainda sugere `--continue`, que o git recusa, e o `--quit` encerra (reproduzido). É o texto da develop, mas a medida do PR, "de 1 para 0", vale só para a falta de `head-name`.

## Parecer
Aprovado, com dois achados recomendados. Com a pasta de rebase sem `head-name`, a recusa passa a sugerir `rebase --quit`, que o git aceita, no lugar do `--continue`, que ele recusa. É um comportamento só, em 3 linhas de código.

afrouxamento real: não. Comparado com a develop, a condição que recusa o envio (`if achadas:`) é a mesma; só muda o texto da recusa. Nenhum teste ou mutante saiu. As quatro asserções alteradas acompanham o texto novo, e a do rebase real parado ficou mais estrita: agora confere a frase inteira.

### As perguntas do brief
**1. A condição é a menor que resolve?** Sim, para o caso do item. É um `elif` que só alcança as duas marcas de rebase e procura um arquivo, a partir da raiz. Não cobre dois estados mais raros, o A1 e o A2. Não bloqueiam: o envio segue recusado, e na sonda do A1 o `--quit` manteve os arquivos e o conflito como estavam. O que se perde no A1 é a continuação do rebase.

**2. A mensagem serve a quem não conhece git?** Sim, no essencial: traz um comando só, pronto para copiar, com o caminho da raiz, e diz que os arquivos ficam como estão. O termo `head-name` não ajuda esse leitor, mas também não o atrapalha. Se o rebase tinha guardado mudanças pelo autostash, o `--quit` as deixa no stash, e o próprio git avisa na hora (reproduzido).

**3. Os outros estados seguem com a saída de hoje?** Sim. Merge, cherry-pick, revert e sequência não passam pela condição nova. O rebase com `head-name` mantém o `--continue`, conferido em pasta montada e em rebase real parado. A aplicação de patches (`applying`) é decidida antes e não muda quando está sozinha.

### O que foi conferido
- `tests.test_pareceres_envio_unico`: 36 testes, OK, nesta cópia.
- Mutação: os 5 mutantes de `tests/mutantes/v052-envio-unico-rebase-sem-head-name.json` não rodaram na máquina do autor nem nesta; a prova é o check "mutação (specs do diff)" desse arquivo, verde no head.
- Sondas em repositório de brinquedo, com git 2.53.0: pasta vazia, só com `head-name`, as duas pastas juntas e rebase com autostash. Outras versões do git não foram medidas.
- Nomes, tamanho e duplicação: sem reparo. Fragmento em `changelog.d/` presente; critério de reversão no PR.

- ci: 6707db3b35a8031e9e0bbee6209923c2f99d3f20 verde
