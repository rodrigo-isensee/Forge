---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-rotulo-negado
commit: 1a3bb110a896941d809e52742582b413dd345ce3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049, item que nega o rótulo não para o passo 5 (PR 1830, E1.4085)

Aprovado, sem bloqueante. Volta por delta: `5a9e70c8b..1a3bb110a` (E1.4077). O ponto recomendado da rodada anterior fechou. Fica um recomendado novo, de severidade baixa, com o detalhe só no relatório.

Gatilhos: todo PR fora da promoção exige os três pareceres (E14.727).

- ci: 1a3bb110a896941d809e52742582b413dd345ce3 verde

Só a `bateria` está pendente, à espera do parecer. A `catraca` e a mutação das três specs do diff estão verdes neste head.

## Achados
- A1 (recomendado) bin/forge-fechar:839 · não explorável: o comentário da função promete parar em toda falha de leitura, mas uma falha do ambiente local nessa leitura não está coberta; tratar a leitura vazia como pedido. A catraca segue exigida.

## Sondas

## Achado anterior
- Leitura do texto do item (rodada em `5a9e70c8b`): **fechado**. A lista de palavras deu lugar à forma fechada (`bin/forge-fechar:846`): só o item inteiro igual à negação do modelo deixa de contar como pedido. Os 19 casos anotados param de novo, em quatro locales, como na `develop`.

## O que foi conferido no delta
- **Comparação com a `develop`:** 6000 corpos gerados (marcador, recuo, continuação, linha vazia, fim de linha, itens vizinhos), em `LC_ALL=C` e `C.UTF-8`, contra um oráculo escrito à parte: nenhuma divergência. Só deixou de parar o corpo em que todo item marcado que cita o rótulo é a negação exata, sem continuação.
- **Contagem:** cada linha de negação aceita conta uma vez e também conta como citação, então uma negação não encobre o pedido de outro item.
- **Ponta a ponta**, no repositório temporário dos testes, com `gh` falso, no locale padrão e em `LC_ALL=C`: a negação exata chega ao merge; oito redações com ressalva, continuação ou segundo pedido param no passo 5 sem merge; o título que cita o rótulo também para.
- **A `catraca` segue barrando:** com a negação exata e a `catraca` vermelha, cancelada, pulada ou à espera do rótulo, o fechamento para no passo 4 sem merge.
- **Texto do PR:** só é lido como dado, com padrões fixos; a mensagem nova da parada não o repete.

## Afrouxamento
**afrouxamento real: não.** O delta aperta a leitura da primeira versão. Nenhuma regra protegida, teste ou check exigido muda.

## Provas
- `tests.test_fechar_rotulo_negado`: 17 testes, `OK`, na cópia de revisão.
- Suíte e mutação: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais e os testes do PR. Varredura de segredos não rodada à parte: o diff não traz configuração nem credencial.
