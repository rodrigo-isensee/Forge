---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-rotulo-negado
commit: 5a9e70c8b4c5d70fe90c439ca05d26fae80002e7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049, item que nega o rótulo não para o passo 5 (PR 1830, E1.4069)

Aprovado, sem bloqueante. Um ponto recomendado, de severidade baixa, na leitura do texto do item (`bin/forge-fechar:840`), foi entregue só no relatório, porque o repositório é público.

Gatilhos: todo PR fora da promoção exige os três pareceres (E14.727), o único que o `forge-check classe` aponta.

- ci: 5a9e70c8b4c5d70fe90c439ca05d26fae80002e7 verde

Só a `bateria` está pendente, à espera do parecer. A `catraca` está verde neste head, sem pedir rótulo.

## Achados

## Sondas

## O que foi conferido
- **A mudança só alcança o passo 5.** `item_pede_rotulo` tem uma única chamada (`bin/forge-fechar:3126`). O passo 4, a conferência dos exigidos antes do merge e a releitura do `--disparo` (`bin/forge-fechar:2860`) não mudaram.
- **O corpo do PR não executa nada.** O texto entra por here-string entre aspas e só é lido por `grep`, com padrões fixos.
- **O passo 5 não é a fronteira.** Ele lê o que o autor declarou. Quem não marca o item já passava por ele antes do PR, como `docs/fechamento-integrador.md` registra. Quem barra o afrouxamento é a `catraca`, que confere o diff com o script da base e não usa o item marcado do corpo para dispensar o rótulo.

## A catraca segue barrando
Sonda no repositório temporário dos testes, com `gh` falso: dois corpos que negam o rótulo, cada um com oito estados da `catraca`, sem e com `--esperar-rotulo`. Foram 32 rodadas, nenhuma com merge.

| Estado da `catraca` | Sem a opção | Com `--esperar-rotulo` |
|---|---|---|
| vermelha | para, código 1 | para, código 1 |
| cancelada | para, código 1 | para, código 1 |
| à espera do rótulo (rodada ou status) | para, código 1 | para, código 6 |
| rodando | para no prazo, código 1 | para no prazo, código 1 |
| só a conferência verde, ou ainda sem rodar | para no prazo, código 1 | para no prazo, código 1 |
| pulada | para, código 1 | para, código 1 |

Controle: com a `catraca` verde, os mesmos corpos chegam ao merge, então a sonda mede a barreira, e não outra parada.

## Leitura do item
Comparação da função com a leitura da `develop` em 45 corpos e dois locales: maiúscula, acento composto e ausente, espaço e marca invisível, html, linha partida, fim de linha, dois itens e byte inválido. Nenhum corpo que parava na `develop` por outro item marcado, em linha própria, deixou de parar. O título que cita o rótulo segue parando.

## Afrouxamento
**afrouxamento real: não.** Nenhuma regra protegida, teste ou check exigido muda. O passo 5 para em menos casos, que é o objetivo do cartão, e o controle do rótulo continua na `catraca`. O mutante trocado em `tests/mutantes/fechar-esperar-rotulo.json` mantém a mesma guarda e o mesmo teste.

## Provas
- `tests.test_fechar_rotulo_negado`: 9 testes, `OK`, na cópia de revisão.
- Suíte e mutação das duas specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as duas sondas locais e os testes do PR. Varredura de segredos não rodada à parte: o diff não traz configuração nem credencial.
