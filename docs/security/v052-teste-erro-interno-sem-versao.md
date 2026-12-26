---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-teste-erro-interno-sem-versao
commit: 6d4de9a7f86c7b4f0f2ef4e4e8218bf39c864487
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052 (E900.173, PR 1757, teste do erro interno na rodada do hook pesado)

afrouxamento real: não. Contra a develop e79e0c23a, o PR muda 2 arquivos: um caso de `tests/test_hooks_pesado.py` e o fragmento em `changelog.d/`. Nenhum arquivo de `hooks/` muda, e as três asserções do caso seguem: a saída "sem a vez", a classe do erro no aviso e um registro só no `erros.log`. Mudaram a entrada e, com ela, o nome da classe esperada.

- ci: 6d4de9a7f86c7b4f0f2ef4e4e8218bf39c864487 verde

Lido nos checks deste commit: suíte 10/10, teto de pulados, verificações longas, instalação, mutação (specs do diff) e catraca, todos com sucesso; os demais pulados são os do push na develop.

## Gatilhos
Gatilhos: nenhum tocado pelo diff (só teste e fragmento); parecer pedido porque o teste guarda um controle do Forge, o `hooks/pesado.py`.

## Achados

## Sondas

## Detalhe dos achados
Sem achado.

1. **O teste ainda prova que o hook recusa como antes: sim.** O pid grande demais falha na consulta ao processo (`hooks/pesado.py:314`), com um erro que não é `ValueError` nem `OSError`, e chega à captura geral (`hooks/pesado.py:593`). Executado aqui: saída 4 e uma linha no `erros.log`.
2. **O hook não mostra o erro interno: sim, visto na execução.** O aviso traz só a classe do erro e o caminho do registro, sem a mensagem interna nem a pilha. O teste confere a classe no aviso; a ausência da mensagem interna ele não afirma, nem antes nem agora.
3. **O teste reprova se a proteção cair: sim.** Em cópia de rascunho, com a captura estreitada para `ValueError` e `OSError`, e depois também com `RecursionError`, a rodada saiu 0 (vez pega) e o teste falhou nos dois casos.
4. **Entrada que saiu do teste: a trava aninhada demais, sem perda de proteção.** Ela cai na mesma captura e, executada aqui, ainda sai 4. A falha na leitura da trava segue coberta por `test_erro_no_meio_da_rodada_sai_sem_vez`, que não mudou.
5. **Dependência da máquina:** a entrada nova não usa o limite de recursão; o erro nasce na conversão do número, antes de qualquer sinal a processo.

Rodado aqui, neste head: os 8 testes da classe `ErroInternoNaRodada`, verdes. A junção da develop não trouxe mudança em `hooks/pesado.py` nem no arquivo do teste.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff e do hook, os testes da classe e um script próprio de rascunho com cópia do hook. O `gitleaks` não está no ambiente; o diff, lido inteiro, não traz segredo.
