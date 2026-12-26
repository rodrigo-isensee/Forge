---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-destino-conferido
commit: 7c33ca9674c7547a24f790ca788a714609c5e988
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, volta de versão com destino conferido (E900.475, PR 1815)

2.ª rodada (E900.483), só o delta da volta E900.482: `27e0b85230d3260f0a1bfd3cd52d906eda9c36e6..7c33ca9674c7547a24f790ca788a714609c5e988`.

## Achados
- A4 (recomendado) bin/forge-voltar-versao:104 · Se a atualização trocou uma pasta por um arquivo de mesmo nome, criar a pasta do destino falha com erro cru, com o plugin já trocado e a branch da volta aberta (reproduzido; igual na `develop`, não veio deste PR). Tratar em item próprio.

## Parecer
**Aprovado.** O A1 está fechado, com teste e mutante. A2 e A3 também. O A4 já existia antes deste PR e não bloqueia.

afrouxamento real: não. O delta só acrescenta uma recusa e torna a cópia mais estrita; nenhuma regra, asserção ou guarda saiu.

- ci: 7c33ca9674c7547a24f790ca788a714609c5e988 verde

Run 51947005295: as 10 partes da suíte, a instalação e a mutação das 4 specs do diff verdes.

### Os achados da 1.ª rodada

| Achado | Estado | Como foi conferido |
|---|---|---|
| A1 | Fechado | As sondas da 1.ª rodada que o provaram agora param antes de trocar o plugin, sem mudar nada. A cópia também não grava dentro de um destino que é pasta |
| A2 | Fechado | Com a `develop` aberta em outra worktree, a branch criada pela volta some e a pessoa fica na branch de antes; com o HEAD solto, no commit de antes |
| A3 | Fechado pelo recado | A recusa segue, e agora sugere ir para a `develop` e rodar de novo. Era uma das duas saídas propostas |

### Alguma volta comum passou a ser recusada?
Não pelo delta. Nove voltas em repositório descartável deram o mesmo resultado na base e no head: comum, esparsa, HEAD solto, a partir de outra branch, atalho interno para arquivo, modo de execução, arquivo que virou pasta, pasta vazia no lugar do arquivo e pasta que virou arquivo (esta falha nas duas: A4).

Seguem as duas recusas já avaliadas na 1.ª rodada; a do atalho para outra pasta do projeto agora está no corpo do PR.

### O tamanho e o corpo batem com o diff?
Sim. O código do item soma 48 linhas novas e 11 removidas num arquivo só, com um comportamento. O corpo e o fragmento descrevem a recusa por pasta, a cópia, a branch apagada e a sugestão da `develop`.

### O que foi conferido
- Os módulos de teste do destino, da volta esparsa e do arquivo escondido no head: 42 testes verdes aqui.
- As oito sondas da 1.ª rodada e as nove voltas acima, base contra head.
- As guardas novas têm mutante declarado; as specs antigas só acompanham as linhas mudadas.
