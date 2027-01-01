---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-renomear-teste
commit: fd9faa6e08a38bbca96f8a03f34ca5eb86a5da46
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, E900.1404 (PR 2038)

Aprovado, sem achado. O que passa a ser aceito é só o teste renomeado com o mesmo conteúdo, como na decisão 7c de 30/12.

Gatilhos: controles do Forge (`tests/catraca.py`).

- ci: fd9faa6e08a38bbca96f8a03f34ca5eb86a5da46 verde

## Há afrouxamento real de controle?
**afrouxamento real: sim.** O teste sem asserção à vista, renomeado com o mesmo `def` na mesma classe do mesmo módulo, era barrado como apagado e deixa de pedir o rótulo. A decisão 7c do dono cobre esse caso; não achei outro. O rótulo do dono segue exigido.

## Por que não passa da decisão
- **Igualdade inteira:** a comparação cobre corpo, argumentos, decoradores, tipo da função e classe; só o nome sai dela (`tests/catraca.py:846-848`).
- **Perda visível segue recusada:** classe pulada e ajudante do mesmo módulo enfraquecido são conferidos antes do corpo (`tests/catraca.py:855`).
- **Um novo por apagado:** só vale nome que não existia na base (`tests/catraca.py:873`), no mesmo módulo (`tests/catraca.py:885`), e o par usado sai da lista (`tests/catraca.py:888`).
- **Ordem mantida:** o par por asserções vem primeiro e não mudou; o novo só entra quando ele falha (`tests/catraca.py:882-885`).
- **Limite que já existia:** o ajudante de outro módulo não é lido, com ou sem troca de nome. O PR não muda isso.
- **Falha fechada:** comparação funda demais segue como apagado (`tests/catraca.py:856-857`). Um literal inteiro de milhares de dígitos interrompe a comparação com erro, sem captura no caminho das regras (`tests/catraca.py:1517`): dá vermelho, nunca verde.
- **Teste existente alterado:** o caso de `tests/test_catraca.py:951` passou a mudar também o corpo e continua exigindo a recusa; o caso antigo é o que a decisão libera.

## Provas
- Comparação própria entre a develop (`7b8e773c2ca6d9a7f1e3442189a0a554fe9bdb72`) e o head, em 20.000 mudanças aleatórias (nome, corpo, decorador, classe, módulo, ajudante, remoção): em 6.632 a branch solta algum teste que a develop barrava. Em todas, desfeita só a troca de nome, a develop também aceita o teste. Nenhuma recusa nova.
- Igualdade do corpo: trechos parecidos (constantes de tipos diferentes, padrões, argumentos, retornos) não se confundem; 0 colisões.
- `tests/test_catraca_renomear_teste.py`: 9 testes, `OK`. Classes `AssercaoNoAjudante` e `TestesAfrouxados` de `tests/test_catraca.py`: `OK`.
- CI do commit revisado: suíte, instalação e mutação da spec do diff verdes; pendentes só os checks que esperam parecer e rótulo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, testes do diff e comparação local em memória, sem rede. A comparação usa módulos sintéticos, com o git simulado; os números da descrição do PR não foram reproduzidos. O custo do par pelo corpo, já apontado no QA, afeta só tempo e não abre caminho de ataque. Suíte e mutação só no CI.
