---
tipo: review
contrato: 1
pedido: <id-do-pedido>
branch: <branch>
commit: <o Revisar-sha do brief (o código revisado, sem os commits de parecer)>
parecer: aprovado
revisor: forge:tech-lead
data: AAAA-MM-DD
---
# Review: <pedido>

Copie para `docs/reviews/<pedido>.md`. Formato: ADR 0004 do Forge; `forge-check docs` valida. Arquivos que começam com `_` são ignorados.

`pedido:` é o id do pedido (o nome do arquivo `docs/pedidos/<id>.md`, local ou na raiz de pedidos) ou `release-X.Y.Z`; nunca o nome da branch. Antes do envio, `forge-check docs <arquivo>` confere o parecer, também a cópia fora da pasta.

Formato do bloco `## Achados` (lido por máquina em `forge-check brief gerar --volta` e conferido por `forge-check docs`): uma linha por achado, `- A<n> (bloqueante|recomendado) <arquivo>:<linha> · <texto>`, sem quebra de linha nem caractere de controle, com até 300 caracteres no texto; só essas linhas entram no bloco (a prosa fica nas outras seções), e parecer reprovado traz ao menos um `bloqueante`. Parecer aprovado traz só linhas `(recomendado)`; sem achados, omita o bloco inteiro (cabeçalho incluído), e nada de "nenhum" dentro dele.

Formato do bloco `## Sondas` (PAR-P1, conferido por `forge-check docs`): em entrega de analisador ou hook, uma linha por sonda executada que prova um bloqueante, `- S<n> · <comando ou entrada literal> · espera: <resultado esperado> · obtido: <resultado obtido>`, numa linha só, sem caractere de controle, com ` · espera: ` e ` · obtido: ` uma vez cada e até 300 caracteres depois do id; só essas linhas entram no bloco, e sem sonda o bloco fica vazio.

Bloqueio (`R-REVIEW`): `bloqueante` é só defeito provado, requisito ou segurança com gatilho; o resto é `recomendado`, não devolve e vira cartão depois do merge (META85). Promover recomendação a bloqueante exige `critério mudou:` com o motivo no achado.

Evidência: a evidência não muda para caber (`reproduzido` não vira `visto`); se o achado não cabe nos 300 caracteres, encurte o texto, nunca a prova.

Avisos (o pre-push e o `forge-check docs` barram): cite o ID da regra, sem copiar a frase dela; cada achado em até 300 caracteres de texto (conta o que vem depois do ` · `; o prefixo `A<n> (...) <arquivo>:<linha>` não conta).

## Achados

## Sondas

## Parecer
Aprovado ou reprovado, com a síntese. Cada ajuste vai em `## Achados` (`bloqueante` = bloqueia), com a explicação aqui: arquivo:linha · problema · sugestão · severidade.

Linha do afrouxamento (no Forge, `R-CONTRIB`; fora dele, opcional): `sim` ou `não`, pela definição da `R-DECISAO`, e o motivo na mesma linha.

afrouxamento real: <sim|não>. <motivo>

Linha de prova do CI (no Forge, PARECER-LE-O-CI; fora dele, opcional): o `gh pr checks` do `commit:` verde, numa linha só, sem nada depois de `verde` (o `forge-check pr` a recusa); o comentário na linha de baixo.

Run do `commit:` cancelado pelo envio de outro parecer: no lugar dela, `- ci: <sha40> verde via <sha40>` (o 2.º, do descendente que só acrescenta pareceres).

O comentário não ressalva o verde: com check vermelho ou pendente, fora os que esperam o parecer ou o rótulo, não grave a linha.

- ci: <sha40> verde
