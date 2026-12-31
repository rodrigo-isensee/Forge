---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-parada
commit: 601630877bf67cd228553c8a5eb5db01aabd0014
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1387 (PR 2030, volta 2)

Aprovado. O conserto do teste instável não esconde defeito: a ferramenta não mudou, e o teste segue provando que a parada acha o processo aberto e o encerra.

Gatilhos: nenhum da lista (`R-SEGURANCA`).

Lido: só o delta de `e7aebb99b93eb3ca3050f15ca04b9ee9f04cba0d` a `601630877bf67cd228553c8a5eb5db01aabd0014`. O `forge-check parecer delta` diz que nenhum arquivo do domínio mudou.

- ci: 601630877bf67cd228553c8a5eb5db01aabd0014 verde

## Achados
- A3 (recomendado) bin/forge-copia:501 · não explorável: só a trava é fechada na saída da criação; os descritores das pastas de cima (:440) e do registro (:610) ficam abertos até a ferramenta sair. Os filhos não os herdam. Fechar os três no mesmo `finally`, sem somar linha.

## Sondas

## Detalhe dos achados
- **A3 segue aberto, sem mudança.** O `bin/forge-copia` é igual ao do código aprovado. Severidade informativa, esforço P, dono: autor do `bin/forge-copia`.
- **Merge `ae99d438ca8547efa801bfcc26055a3424d9b888`:** o patch do PR é o mesmo; muda só uma linha de contexto em `tests/test_testes_tocados.py`, vinda da develop.

## Respostas às perguntas
1. **A janela deixa processo vivo?** Não. Entre dizer o número e virar o comando, o filho morre pela parada. Medido nas quatro combinações do teste: sai pelo sinal 15 sem a espera extra e pelo 13 com ela, nunca com 0. O 13 explica o vermelho antigo, que só aceitava 15 e 9.
2. **Encerra processo alheio?** Não. Na sonda, a parada sinalizou um grupo só, o do filho, e um processo vizinho seguiu vivo. O filho, que nessa janela ainda tem o tratador da ferramenta, não sinalizou ninguém. Por leitura, ele não passa da conferência de que o número é de um filho seu (`bin/forge-copia:377`).
3. **O teste perdeu conferência?** Não a que protege isso. Ele ainda exige que a parada tenha sinalizado o filho, que o filho tenha acabado e que a ferramenta saia pelo SIGTERM (`tests/test_copia_parada.py:408`). O mutante que tira a espera pelo número (`encerrar(True)`, em `tests/mutantes/v052-copia-parada.json`) aponta para este teste, e o job está verde no CI.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhum controle mudou. A asserção do teste aceita mais estados de saída (qualquer um menos 0), porque todos significam que o comando não foi até o fim; em troca, o teste cobre também a janela descoberta. O sinal parte agora do próprio filho, então não chega antes de ele existir.

## Provas
- `tests.test_copia_parada.NoProcesso`: 6 testes, `OK`.
- Uma sonda própria, com quatro combinações, só em processos dela.
- Suíte, mutação e instalação: só no CI, verdes no commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, a sonda e a classe do teste mudado.
