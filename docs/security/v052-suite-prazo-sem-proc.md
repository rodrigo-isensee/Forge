---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-suite-prazo-sem-proc
commit: 868c024ebd29d851998c51ccc91785776687222f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, E900.415 (PR 1804)

Aprovado, com uma recomendação que não bloqueia. Quando a leitura do `/proc` falha no estouro do prazo, a parte agora encerra os grupos dos filhos, avisa o que não leu, publica a anotação e sai vermelha. Antes, a exceção interrompia o encerramento.

Gatilhos: CI/CD (execução da suíte e anotação do check; `scripts/suite-partes.py`, chamado pelos workflows).

- ci: 868c024ebd29d851998c51ccc91785776687222f verde

## Achados
- A1 (recomendado) scripts/suite-partes.py:128 · não explorável: o aviso sai quando a leitura falha como um todo; a falha na leitura de um processo isolado, ou uma listagem vazia, segue sem aviso, igual à develop. A parte sai vermelha do mesmo jeito. Contar os não lidos e incluí-los na linha de aviso.

## Sondas

## Respostas às perguntas
1. **Com o `/proc` ilegível, sobra processo vivo fora dos grupos sem aviso?** Com a leitura toda falhando, pode sobrar, mas com aviso: a linha do descritor 2 (`scripts/suite-partes.py:143-144`) diz que só os grupos dos filhos foram encerrados. Na falha parcial (A1), pode sobrar sem aviso, como já acontece na develop.
2. **O estouro do prazo pode sair verde em algum caminho?** Não achei nenhum. Na execução, o tratamento do estouro termina em código 1 (`:510-514`), e uma exceção não prevista ali também encerra com código diferente de zero. Na descoberta, a saída com código 1 está num `finally` (`:203`). O passo do CI usa `pipefail`, então o código chega ao job.
3. **O aviso novo publica texto sem controle?** Não. A única parte variável é o nome da classe da exceção (`:138`); a mensagem dela e caminhos não entram.
4. **O encerramento pode alcançar processo de fora da parte?** Não. Na falha, a lista de descendentes fica vazia e restam só os grupos dos filhos que a própria parte abriu (`:140`).

## Há afrouxamento real de controle?
**afrouxamento real: não.** Em relação à develop, o encerramento cobre um caso a mais. O prazo, a guarda de completude e o código de saída não mudaram, e nenhuma asserção de teste saiu. O teste do caso normal ganhou uma: com o `/proc` legível, o aviso não aparece.

## Provas
- Sonda de brinquedo sobre `matar_tudo`, na develop e no head, com um filho, um neto no grupo dele e um neto em sessão própria. Em três formas de falha total, a develop saiu por exceção com os três vivos; o head encerrou o filho e o neto do grupo e imprimiu o aviso.
- Na mesma sonda, em duas formas de falha parcial, develop e head deram o mesmo resultado: grupo encerrado, neto em sessão própria vivo, sem aviso (A1). Sem falha, os dois encerraram tudo e não avisaram.
- `tests.test_suite_partes.PrazoDaParte`: 15 testes, `OK`, na cópia de revisão.
- Suíte (10 partes) e mutação da spec do diff: verdes no CI do commit revisado, rodada 51883754815.

## Riscos aceitos e ferramentas
Nenhum risco aceito. As falhas foram injetadas na leitura; não testei num `/proc` de fato ilegível. Ferramentas: leitura do diff, a sonda acima e os testes do diff. Faltou no ambiente o `gitleaks`; li o diff inteiro e não há segredo nele. Suíte e mutação só no CI.
