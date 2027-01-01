---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-decisao-por-ids
commit: d837a3c45c6aab150922e1700fc3cd4bbbc965a5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, E900.1409 (PR 2035)

Aprovado, sem achado. A referência por itens só acrescenta linhas ao brief e um aviso à conferência; nada do que a develop exige deixou de ser exigido.

Gatilhos: nenhum da lista; revisão pedida pelo brief, porque a mudança toca a conferência das decisões do dono (`bin/forge-check`).

- ci: d837a3c45c6aab150922e1700fc3cd4bbbc965a5 verde

## Achados

## Sondas

## Respostas às perguntas
1. **O texto do pedido injeta linha ou instrução no brief?** Linha, não. O início da decisão passa por `chave_da_decisao` (`bin/forge-check:9929`), que troca todo caractere de controle por espaço antes do corte em 90 (`bin/forge_decisao_ids.py:95`). Nove separadores e controles testados (retorno de carro, tabulação vertical, quebra de página, separadores Unicode, inversão de direção, escape de terminal, nulo): sempre uma linha só. No aviso, o texto ainda sai entre aspas e com escape. O texto da decisão continua sendo texto do dono, menor que a cópia inteira que a develop já faz para as aplicáveis.
2. **Estoura tempo?** Não. Onze formas repetidas, em linhas de 100 mil e 400 mil caracteres, na decisão e no Entregar: no máximo 0,95 s. Lista de 20 mil IDs contra 2 mil: 5 s. O pedido real, com 186 decisões: 0,04 s.
3. **Estoura tamanho?** Cada referência é curta, mas a quantidade não tem teto: 2 mil decisões com `itens: todos` geram 2 mil linhas. O brief acima do teto de caracteres continua recusado (`bin/forge-check:11092`), então o excesso barra e não passa calado. Quem escreve essas linhas é o próprio registro do dono; sem caminho de ataque, fica como observação. No pedido real, as três consultas testadas não geram referência.
4. **Faz passar por decisão do dono o que não é?** Não. A entrada são só as linhas que `e_linha_de_decisao` já reconhecia (`bin/forge-check:9942`). Decisão de outro papel, decisão técnica e citação da frase no meio do texto, todas com o campo `itens:`, ficaram de fora. A referência traz arquivo e linha e manda ler na fonte.

## Há afrouxamento real de controle?
afrouxamento real: não. As faltas que reprovam (decisão aplicável, ADR e referência a outro pedido, `bin/forge-check:10888-10903`) são as mesmas da develop. O aviso novo é só informativo e não troca nenhuma recusa. O hash do bloco de decisões não mudou. Nenhum teste existente foi alterado.

## CI e testes
No commit revisado, as 10 partes da suíte, a instalação, as verificações longas, a conferência da catraca e a mutação das 3 specs do PR terminaram verdes; falta só o rótulo. Os 21 testes novos passam também aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais e os testes novos. Suíte e mutação só no CI.
