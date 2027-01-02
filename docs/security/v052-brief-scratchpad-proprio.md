---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-brief-scratchpad-proprio
commit: 5527045e61985039187b2c9f5d1c89065a69ef89
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, pasta de rascunho própria de cada delegação (E900.2044, PR 2129)

Aprovado, com uma recomendação que não é explorável.

afrouxamento real: não. Nenhuma recusa sai: a conferência da forma fechada continua e agora lê o nome inteiro da pasta, não só o pedido e o tipo da etapa. A asserção mudada em `tests/test_brief_gerar_sem_bash.py:171` só troca o nome esperado. A catraca pede o rótulo porque `bin/forge-check` é arquivo protegido.

## Gatilhos
Gatilhos: caminho protegido da catraca (`bin/forge-check`).

## Achados
- A1 (recomendado) bin/forge-check:12777 · não explorável: a troca de `_` por `-` alcança o id do pedido: `a_b` e `a-b`, com a mesma etapa coberta, recebem a mesma pasta; na develop eram duas. Correção: tirar essa troca do id, que a forma fechada já aceita com `_`.

## Sondas

## Detalhe dos achados
**A1**, severidade informativa, esforço P, dono: o autor do PR. Reproduzido com os dois ids e a etapa E1.1: o head dá `a-b-codigo-E1.1` aos dois; a develop dava `a_b-codigo` e `a-b-codigo`. Não há caminho de ataque: quem escolhe o id é quem abre o pedido, e o efeito é um rascunho gravado por cima de outro. Nenhum pedido de hoje tem `_` no nome do arquivo. O teste e o mutante dessa troca mudam junto. O corpo do PR diz que o pedido com `_` passou a receber a linha; na develop ele já a recebia.

## Respostas ao brief
- **O nome sai da pasta?** Não. Em 31 nomes de branch hostis (subida de pasta, ponto solto, barra invertida, ponto largo, subida codificada), o resultado foi sempre um nome só, sem barra e sem dois pontos seguidos. O id do pedido com barra ou só com pontos segue sem a linha, como na develop.
- **Injeta texto ou comando na instrução?** Não por esta linha. Quebra de linha, separador de linha Unicode, controle de terminal, inversão de texto, crase, cifrão, chaves, ponto e vírgula e espaço viram hífen. Nome que começa com hífen não vira opção, porque o pedido vem antes.
- **Duas delegações caem na mesma pasta?** Não, com etapas cobertas diferentes no mesmo pedido, que é o caso do defeito medido. Os casos que sobram, além do A1, já eram iguais na develop: a mesma etapa coberta gerada para duas branches; e, sem etapa coberta e com as cópias ainda não criadas, branches que só diferem no prefixo, em `_`, em `/` ou em letra acentuada. O brief de código sem etapa coberta é recusado na selagem quando o pedido tem etapas.

## O que foi conferido
- As mesmas entradas no head e na base b29df6a8ea9b4c029491e41f7ac971bc0dd2377d: branches, ids de pedido, destinos e pares de nomes parecidos.
- `tests/test_brief_scratchpad_proprio.py` e `tests/test_brief_gerar_sem_bash.py` no head: 26 testes verdes aqui.
- CI do head (run 53308423548): as 10 partes da suíte, a instalação e a mutação verdes. Pelo registro, os 8 mutantes de `tests/mutantes/v052-brief-scratchpad-proprio.json` morreram, um deles por erro do teste declarado.

## Limites
- O nome da pasta é uma instrução ao agente: nada impede, na execução, que ele grave fora dela. Já era assim na develop.
- O tamanho do nome não tem teto: uma branch de 300 caracteres dá um nome de 325, que o sistema de arquivos recusa ao criar. Não há perda.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, sondas em repositório descartável e o CI; nenhuma varredura adicional foi rodada.
