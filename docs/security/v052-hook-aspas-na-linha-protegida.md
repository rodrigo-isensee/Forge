---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-hook-aspas-na-linha-protegida
commit: d605f237ff16b044581920b646ffb8f86317fbbd
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1074 (PR 2000)

Aprovado, sem achado causado por este PR. A guarda das linhas protegidas do pedido passa a conferir também a leitura de aspas da edição, sem deixar de conferir a literal.

Gatilhos: controles do Forge (`hooks/conformidade.py`).

- ci: d605f237ff16b044581920b646ffb8f86317fbbd verde

## Achados

## Sondas

## Respostas às perguntas
1. **A mudança só aperta?** Sim. A leitura literal da develop continua, e a das aspas se soma a ela: basta uma das duas tirar a linha para recusar (`hooks/conformidade.py:1945`).
2. **A outra guarda que usa a mesma função muda?** Não. A das decisões do dono chama a função sem o parâmetro novo, que nasce desligado (`hooks/conformidade.py:1949`, `hooks/conformidade.py:2024-2028`).
3. **A leitura das aspas acompanha a edição?** Nos casos de texto novo não vazio, sim, contra um modelo da edição escrito à parte pelo revisor. O programa da edição é compilado e não foi lido.
4. **Resta lacuna?** Há uma anterior a este PR, na mesma guarda, com a mesma resposta do hook na develop e no head. Gravidade baixa. Não é causada nem agravada por este diff, não bloqueia, e foi relatada ao responsável para virar cartão.
5. **O custo cresce?** Pouco: cerca de 0,01 s por edição num texto de 1 MB, com o limite do hook em 10 s.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma recusa saiu, nenhum papel ganhou permissão e nenhum teste existente foi alterado. O único efeito na guarda é recusar mais.

## Provas
- Onze sondas do hook, com casa e projeto descartáveis, na develop (`15d93b6c49de42a3d3e88e649d4c1ef7a6a15f0f`) e no head: respostas iguais nas duas.
- 20000 edições geradas de texto novo não vazio, com aspas retas e curvas, no head: nenhuma diferença entre a leitura do hook e o modelo do revisor.
- `tests/test_historico_sem_remover_selo.py`: 7 testes, `OK`, na cópia de revisão.
- Suíte e mutação da spec do diff (`tests/mutantes/v052-hook-aspas-na-linha-protegida.json`): verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas acima e o teste do diff. Suíte e mutação só no CI; os logs do CI não foram lidos, só os checks.
