---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-vermelho-k
commit: 0b0fc9933736bdd9684e04f4ab843a43a017a508
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.852 (PR 1969, revalidação)

Aprovado, sem achados. A volta fecha o A1 e o A2: o filtro agora vale também na suíte montada à mão, e o filtro repetido que não casa com nada é apontado e tira o veredito da rodada.

Gatilhos: nenhum da lista (o diff não toca hook, regra, CI nem caminho protegido); revisão pedida pelo brief, porque a saída é evidência de parecer.

- ci: 0b0fc9933736bdd9684e04f4ab843a43a017a508 verde

## Achados

## Sondas

## Delta lido
De add95f89c a 0b0fc9933, um commit. No domínio, só `bin/forge-testes`; fora dele, o texto do changelog, três specs de mutação e um arquivo de teste. Nada além dos dois achados mudou de comportamento.

- **A1 do QA (suíte montada à mão ignorava o filtro): fechado.** O filtro passou a agir na suíte já carregada (`bin/forge-testes:1244-1263`). Teste: `test_filtro_vale_na_suite_montada_a_mao`.
- **A2 do QA, o mesmo A1 da revisão de código (filtro repetido sem par): fechado.** Sai a linha `filtro sem par`, com a cópia em que ele não casou, e a rodada sai 2 (`bin/forge-testes:1506-1509`). Teste: `test_filtro_sem_par_ao_lado_de_outro_que_casa_e_apontado`.

## Respostas às perguntas
1. **O filtro hostil forja saída ou registro pela linha nova?** Não. Ela usa o mesmo escape das outras linhas (`bin/forge-testes:1508`). O filtro que imita a própria linha `filtro sem par` saiu dentro das aspas, numa linha só.
2. **O filtro com hífen vira opção?** Não. Textos iguais às opções internas foram tratados como filtro.
3. **Falha de carga vira vermelho provado por causa do filtro?** Não. A falha de carga fica na suíte e não conta como filtro sem par (`bin/forge-testes:1255-1257`). O veredito do mesmo teste, com e sem filtro, foi igual nos quatro modos de falha sondados.
4. **Módulo sem registro esconde o filtro sem par?** A lista daquela cópia é esquecida, mas a rodada já sai 2 (`bin/forge-testes:1473-1474`). Falha fechada.

## Há afrouxamento real de controle?
**afrouxamento real: não.** O delta só aperta: dois casos que saíam 0 com filtro sem efeito agora saem 2. Sem `-k`, o caminho é o de antes. Nenhum código em `bin/`, `hooks/`, `scripts/` ou no CI lê a linha nova, e nenhuma asserção de teste saiu.

## Provas
- 16 filtros hostis sem par, ao lado de um que casa, em repositório descartável: quebra de linha, controles, sequência de terminal, separadores e inversão de direção, largura zero, hífen e opções internas, aspas, imitação de campo e de JSON, colchete aberto, byte inválido e 5 mil letras. Em todos: saída 2, uma linha `filtro sem par`, nenhum caractere de controle na tela e uma linha só no registro.
- Falha só na base, com e sem filtro, em quatro modos (nome ausente na importação, erro na montagem da suíte, módulo pulado, erro no nível do módulo): nenhum deu prova, e o filtro sem par saiu 2.
- `tests/test_forge_testes_vermelho_k.py` e `tests/test_forge_testes_vermelho_teste.py`: 22 testes, `OK`, na cópia de revisão.
- Suíte e mutação das três specs do PR: verdes no CI do commit revisado. A mutação não foi rodada localmente.

## Histórico
- Rodada 1 (E900.846), no commit ebd3c79174c55be29758eba80c1c7d72afef1fbb: aprovado, sem achados. Texto inteiro no git, commit 8fe3dfc63a94bc57b868e4186976715785fb9121. Seguem valendo os limites conhecidos de lá: o código de saída 0 é o mesmo na prova restrita e na inteira; teste fora do filtro que falhe no HEAD não aparece; filtro maior que o limite do sistema sai 2.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, as sondas acima e os testes do diff. Suíte e mutação só no CI.
