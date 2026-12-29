---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-vermelho-k
commit: ebd3c79174c55be29758eba80c1c7d72afef1fbb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.846 (PR 1969)

Aprovado, sem achados. A prova com filtro diz que foi restrita, na primeira e na última linha e no registro. O filtro hostil não vira opção, não forja linha e chega inteiro ao processo filho.

Gatilhos: nenhum da lista (o diff não toca hook, regra, CI nem caminho protegido); revisão pedida pelo brief, porque a saída é evidência de parecer.

- ci: ebd3c79174c55be29758eba80c1c7d72afef1fbb verde

## Achados

## Sondas

## Respostas às perguntas
1. **O filtro hostil vira opção?** Não. Ele vai ao filho em JSON, num argumento só, preso ao nome da opção por `=` (`bin/forge-testes:1259-1261`), sem shell. Os argumentos recebidos pelos dois filhos foram lidos e comparados: cinco, sempre os mesmos, com o filtro idêntico ao digitado.
2. **Forja linha na saída ou no registro?** Não. Na tela, o filtro sai escapado (`bin/forge-testes:1156-1158`). No registro, sai escapado e sem espaço cru, num campo só (`bin/forge-testes:1165`). O texto que imita os campos `saida=` e `modo=` ficou dentro do campo `filtro=`.
3. **A prova restrita se confunde com a inteira?** Não, para quem lê a saída ou o registro. O filtro aparece na primeira linha (`bin/forge-testes:1406`) e a última diz que não vale como a prova inteira (`bin/forge-testes:1498`). No registro, o modo é `vermelho-restrito` (`bin/forge-testes:1499`). Vale também para o filtro vazio e para o asterisco, que casam com tudo.
4. **Filtro que não casa com nada passa como prova?** Não. Vazio em qualquer das duas cópias sai 2, sem veredito (`bin/forge-testes:1452-1457`).

## Há afrouxamento real de controle?
**afrouxamento real: não.** Sem `-k`, a saída, o código e o registro são os da base. Com `-k`, a ferramenta passa a aceitar o que recusava, mas o resultado sai marcado como restrito, e já era possível provar uma classe ou um teste só. Nenhum portão em `bin/`, `hooks/`, `scripts/` ou no CI lê esse veredito, e nenhuma asserção de teste saiu.

## Limites conhecidos, sem ação pedida
- O código de saída 0 é o mesmo na prova restrita e na inteira: quem lê só o código não as distingue. Nenhum código do repositório o lê assim, e a ajuda da ferramenta diz que a restrita não vale como a inteira.
- Um teste fora do filtro que falhe no HEAD não aparece. É o que a marca de restrita avisa.
- Um filtro enorme (60 mil letras acentuadas) passa do limite do sistema para um argumento: sai 2, com o erro do sistema, sem prova e sem linha no registro. Falha fechada.

## Provas
- 18 filtros hostis, em repositório descartável com registro próprio: quebra de linha (LF, CR, NEL, U+2028, U+2029), tabulação e outros controles, sequência de terminal, inversão de direção, largura zero, espaços não comuns, byte inválido, aspas, imitação de campo, imitação de JSON, textos iguais às opções internas, vazio e asterisco. Em todos: argumentos do filho corretos, uma linha só no registro, primeira e última linhas marcadas, nenhum controle na saída.
- Sem filtro, versão da base e a do PR comparadas em quatro alvos (módulo, classe, teste e nome inexistente): saída e código iguais; registro igual, fora hora, duração e carga da máquina.
- `tests/test_forge_testes_vermelho_k.py` e `tests/test_forge_testes_vermelho_teste.py`: 16 testes, `OK`, na cópia de revisão.
- Suíte e mutação das duas specs do PR: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas acima e os testes do diff. Suíte e mutação só no CI.
