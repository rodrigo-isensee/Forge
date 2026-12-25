---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-teste-removido
commit: 354dfa76ac7c9aa7c70803af7fccef910d47445c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052 (E900.224, PR 1765, teste removido fora do brief na abertura do PR, head 354dfa76)

## Achados
- A1 (recomendado) bin/forge-abrir-pr:271 · Sonda: teste removido declarado só no brief selado anterior da branch passa no `entrega`, que une os briefs, e a abertura o recusa; na develop a abertura aceitava. Contorno: redeclarar no brief dado. Usar a mesma união ou registrar o limite.
- A2 (recomendado) bin/forge-abrir-pr:25 · O docstring do topo ainda diz que a falta `brief:` não acusa testes `tests/test_*.py`; o removido sem declaração agora é acusado. Acrescentar "presentes no HEAD".
- A3 (recomendado) bin/forge-abrir-pr:171 · `teste_do_head` dá verdadeiro também para o teste que não está no HEAD, o caso que a guarda trata. Trocar o nome (ex.: `teste_so_declarado`) e pôr parênteses no `and` dentro do `or` da linha 175.

## Sondas

## Parecer
Aprovado, com três recomendações. O caso do pedido está corrigido: o teste removido que o brief dado não declara recusa a abertura, sem chamar o `gh`.

- afrouxamento real: não. A mudança só tira casos dos sempre aceitos; nenhum arquivo recusado na develop passa a ser aceito.

### Respostas do brief
1. **Abertura e entrega.** Comparei a função da abertura com o `forge-check entrega` em repositório temporário:

| Mudança | Sem declaração | Declarada no brief dado | Declarada só no brief anterior da branch |
|---|---|---|---|
| Teste novo | as duas aceitam | as duas aceitam | as duas aceitam |
| Teste alterado | as duas aceitam | as duas aceitam | as duas aceitam |
| Renomeado, nome novo | as duas aceitam | as duas aceitam | as duas aceitam |
| Renomeado, nome antigo | as duas recusam | as duas aceitam | abertura recusa, entrega aceita (A1) |
| Removido | as duas recusam | as duas aceitam | abertura recusa, entrega aceita (A1) |

   Com um brief só na branch, o resultado é o mesmo. A diferença do A1 aparece com mais de um brief selado de código antes da abertura. Não bloqueia: erra para o lado estrito, a mensagem diz o arquivo, redeclarar resolve, e a abertura já lia só o brief dado para os outros arquivos. Mas o caso cabe no critério de reversão escrito no PR ("abertura recusada por teste que o `forge-check entrega` aceita"): trate o A1 ou ajuste o critério, para ele não disparar por um limite conhecido.
2. **Condição da linha 175.** Correta, e a precedência do Python dá o resultado pretendido. É curta, mas não a mais clara (A3). Alternativa menor: com a `raiz`, montar o padrão `aceito` sem a parte de `tests/test_`, o que dispensa a função interna.
3. **Docstring do topo.** Desatualizado na linha 25 (A2), severidade recomendado: o docstring da função e o changelog descrevem o comportamento novo, e a mensagem de falta é explícita.
4. **Mutantes.** A lista confere com o diff: a exclusão do teste nos sempre aceitos e a precedência do declarado (linha 175), e os dois operandos da linha 172 (a `raiz` e o prefixo do teste). Quatro guardas, quatro mutantes, cada um com teste de comportamento; a mutação da spec está verde no CI.

### Checklist
Escopo e tamanho dentro do limite (+7 -2 de código), commits coerentes com o teste vermelho antes da correção, fragmento de changelog presente.

### Provas
- Testes do diff: `tests.test_forge_abrir_pr`, classes `RealinhadoComoNoEntrega` e `ForaDoBriefDireto`: `Ran 10 tests`, `OK`. A suíte inteira não foi rodada aqui.
- ci: 354dfa76ac7c9aa7c70803af7fccef910d47445c verde

Runs do head: CI 51812262179 e Catraca 51812262127, com as 10 partes da suíte, a instalação, as verificações longas e a mutação da spec verdes.
