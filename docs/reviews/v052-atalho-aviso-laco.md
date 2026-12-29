---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-atalho-aviso-laco
commit: 9f868e2b51114af3a0179e841c71f31234e90b58
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, aviso do atalho sobre a limpeza periódica (E900.648, PR 1936)

## Parecer
**Aprovado**, sem achados. A abertura passa a dizer na tela o que antes só ia ao registro, e o resto do atalho fica igual: são 6 linhas num bloco só, com um comportamento.

afrouxamento real: não. O bloco novo só escreve na saída de erro e liga a pausa de leitura que já existia. Nenhuma recusa, trava, asserção ou invariante saiu, e o que a limpeza apaga não muda.

- ci: 9f868e2b51114af3a0179e841c71f31234e90b58 verde

Run 52450651372: as 10 partes da suíte, a instalação e a mutação da spec do diff verdes; catraca verde no run 52450651392.

### Conferência do pedido
| Pergunta | Resposta |
|---|---|
| A condição é a mesma da ferramenta? | Sim. A `forge-copia` recusa pela presença da variável no ambiente (bin/forge-copia:1896), e o atalho testa a presença (scripts/jarvis-forge:472), então a variável vazia também avisa. |
| Só avisa quando há laço? | Sim. O bloco usa a mesma condição de `iniciar_soltar`: com `FORGE_LIMPEZA=0` não há laço nem aviso. |
| Sai uma vez, antes de abrir? | Sim. Fica no corpo do script, fora da função do laço e antes do `claude`. O teste espera três voltas do laço e conta um aviso, anterior à abertura. |
| No tmux vale o ambiente do servidor? | Sim. A primeira passada termina no `exec tmux`, antes do bloco; quem avalia a condição é a reentrada, no mesmo ambiente que o laço herda. |
| O código de saída muda? | Não. O teste abre com o `claude` falso saindo com 7 e recebe 7. |
| `--limpar`, `--atualizar-vigente` e a sessão já aberta mudam? | Não. Os dois modos saem antes do bloco, e a sessão reanexada não roda o script de novo. |

### Testes
- `tests.test_jarvis_forge_limpeza` na cópia de revisão: 28 testes, todos verdes.
- Os mesmos testes com o atalho da base `a6db72eb6a688879da36fc1e0bd6d184b0ddb02e`: falham três dos quatro novos, como o corpo do PR diz. O quarto confere os casos sem aviso, e é ele que a spec de mutação aponta para as duas partes da condição.
- `tests/mutantes/v052-atalho-aviso-laco.json` cobre as duas partes da condição, a variável vazia e a pausa de leitura; a rodada é a do CI.
- O ambiente dos testes descarta a variável herdada, então o resultado não depende de onde a suíte roda.
- `shellcheck` no atalho: sem aviso.

O fragmento do changelog descreve o que muda e o que não muda, e o critério de reversão do PR é observável.
