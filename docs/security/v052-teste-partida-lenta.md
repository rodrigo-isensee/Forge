---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-teste-partida-lenta
commit: ec01c03973f28d9daa5ffffc85a16ce919290929
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.690 (PR 1945)

Aprovado, sem achados. A mudança é só de teste: a partida lenta passa a ter folga em relação aos prazos do hook, e o teste ainda cai com o defeito que guarda.

Gatilhos: autorização (teste que guarda a recusa do merge no hook `parecer`).

- ci: ec01c03973f28d9daa5ffffc85a16ce919290929 verde

## Achados

## Sondas

## Respostas às perguntas
1. **Com o defeito de volta, o teste cai?** Sim. Num clone descartável, com a idade do processo sempre em zero (`hooks/_comum.py:2999`, a mesma troca do mutante de `tests/mutantes/v0481-prazo-forge-3.json` ligado a este teste), ele falha com "o corte de 10 s matou o hook, e o Claude Code liberaria o merge".
2. **Algo em `hooks/` mudou?** Não. O diff tem dois arquivos: `tests/test_hooks.py` e o fragmento do changelog.
3. **As asserções continuam?** Sim, as mesmas: corte de 10 s, código de saída 2 e a mensagem da `R-REVIEW` com o prazo de 7,5 s (`tests/test_hooks.py:4474-4480`).
4. **O teste traz risco próprio?** Não. O `git` lento fica na pasta temporária do teste, entra só no `PATH` do processo filho e a pasta é apagada no fim.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhum hook, regra, prazo de produção ou asserção mudou. Mudaram só o atraso simulado (de 3 s para 2 s) e a origem da lentidão do `git`, e o defeito guardado segue detectado.

## Provas
- Classe `PrazoVencidoNaSessaoDoForge` na cópia de revisão: 11 testes, `OK`, com carga de cerca de 20 em 4 núcleos.
- O mesmo cenário medido 8 vezes por versão, sem o corte, na mesma máquina carregada: no código do PR, a recusa saiu entre 8,01 e 8,10 s, sempre pelo prazo de 7,5 s; com o defeito, o fim ficou entre 10,13 e 10,22 s, sempre além do corte.
- Suíte: verde no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do cálculo do prazo, o teste da classe e a medição acima. Suíte só no CI.
