---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-em-lote
commit: 5d805ca6643800dd19f1300d895e9c9edd75f7ea
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, etapas conferidas lidas em lote (E900.102, PR 1745)

## Sondas

## Parecer
**Aprovado.** Os quatro achados da rodada anterior estão fechados e o delta não traz achado novo.

afrouxamento real: não. A mudança troca a forma de ler o git, não o que conta como etapa conferida. A única diferença de resposta é mais estrita: `Branch:` com expressão do git no lugar do nome deixa a etapa aberta.

- ci: 5d805ca6643800dd19f1300d895e9c9edd75f7ea verde

O check `catraca` vermelho nesse commit é de uma rodada antiga; a conferência da rodada mais nova está verde e falta só o rótulo do dono.

**Delta lido:** de `710a937dc` a `5d805ca66`, sem os pareceres.

### Achados anteriores
| Achado | Situação | Prova |
|---|---|---|
| A1, mutação vermelha da spec antiga | fechado | `tests/mutantes/v0432-integracao-2.json` verde no CI, em cerca de 2 min; no delta só o campo `testes` mudou, e os 15 mutantes seguem lá |
| A2, nome do passo do git sem teste | fechado | `tests/test_entrega_git_falha.py:230` confere o nome do passo em cada falha do `delta` e do `parecer delta` |
| A3, equivalente falso | fechado | a declaração saiu; `test_ciclo_por_git_replace_acaba` falha por asserção, com teto de 3 s de CPU, e a spec está verde no CI |
| A4, volta sem aviso | fechado | `bin/forge-check:9942` avisa no stderr o passo que falhou; três mutantes novos e dois testes cobrem o aviso e o stdout intacto |

### A leitura anterior vale para este head?
Sim. No `bin/forge-check`, o delta só cria a função do aviso e a chama nos dois pontos que já devolviam o lote vazio. A escolha da ref, a caminhada no grafo e a leitura uma a uma são as mesmas.

### A leitura em lote está clara, e a volta não esconde erro?
- **Clara:** um `for-each-ref`, um `rev-list --parents` e uma caminhada por branch, em função própria e curta. O texto dela diz quais branches ficam de fora do lote e por quê.
- **Não esconde:** código de erro em qualquer dos dois comandos descarta o lote inteiro, mesmo com saída bem formada, e agora avisa qual passo falhou. A resposta e o código de saída são os da leitura de antes. O tempo esgotado sobe, e o pedido não muda.

### As duas specs antigas seguem provando o que provavam?
Sim.
- As trocas reancoradas seguem as mesmas guardas: a linha que não é entrega conferida não entrega a etapa, e o commit fora da branch do brief também não.
- Nos 13 mutantes com teste estreito, a exigência fica mais precisa: cada um tem de cair no teste nomeado. Os módulos inteiros seguem na suíte.
- Na `tests/mutantes/v047-proximo-por-etapa.json`, o mutante do head ausente passou ao teste do lote com erro, porque só a volta uma a uma alcança aquela linha.

### A isenta retirada podia sair?
Sim. O trecho que ela isentava não existe no `bin/forge-check` da base (`git grep` em `d744a265`, sem resultado): ela já não cobria nada.

### Provas
- CI: suíte em 10 partes, instalação, verificações longas e as cinco specs de mutação do diff verdes no commit revisado e no head do PR, que só acrescenta um parecer.
- Local: 25 testes, OK: a classe do lote, a da falha do git no `delta` e os testes estreitos das specs antigas.
- `forge-mutante --conferir` contra a base: os trechos das specs do diff estão no lugar. Nenhum mutante rodou aqui; a prova da mutação é a do CI.
- Tamanho: 35 linhas novas em `bin/forge-check`, dentro do limite por item.
