---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-teste-recursao-pilha
commit: 738dbf38723e2cc74d7a0bfbf5766913cead474e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, PR 1766 (E900.182, parecer da E900.227)

## Parecer
Aprovado, sem achados. Os dois testes deixam de depender do tamanho da pilha da máquina e o ramo do RecursionError segue provado.

afrouxamento real: não. Comparado com a develop, nenhum caso sai e o código de `bin/` não muda. Onde a asserção aceita um segundo motivo de recusa, entrou um caso novo que exige o RecursionError em qualquer pilha.

### As perguntas do brief
**1. Aceitar dois motivos enfraquece a prova?** Não, no conjunto.
- O JSON fundo continua exigindo a recusa, sem `Traceback` e sem promoção, com um de dois motivos nomeados: o RecursionError ou o manifesto que não bate com a pasta. Outro motivo reprova.
- O que esse caso deixou de garantir sozinho com a pilha sem limite, o caso injetado de `LimpaEspera` garante: exige `RecursionError.*funda` e a espera apagada.
- Tirei o `RecursionError` do `except` em `bin/forge-copia:1076`, numa cópia de rascunho: com 8 MiB caem os dois testes; sem limite cai o de `LimpaEspera`, pelo erro injetado.
- Sem limite, o de `Selar` (modo `--seco`) não vê essa troca. É aceitável: os dois modos passam pelo mesmo `except`, e o outro teste a pega.

**2. A injeção só alcança o manifesto marcado?** Sim. A troca do `json.loads` vale só no processo filho e só levanta o erro quando o conteúdo é exatamente `"injetada"`, que só a espera `d` tem; o resto vai ao leitor real. O próprio teste confirma: as outras esperas saem cada uma pelo seu motivo, e a boa é promovida na mesma rodada. Se a injeção deixasse de alcançar o manifesto, o motivo seria outro e o teste cairia.

**3. O teste segue legível, com o docstring verdadeiro?** Sim. Os dois docstrings dizem por que há dois motivos e onde o RecursionError é provado, e conferem com o que rodei. A injeção usa o `gancho` que o módulo já tinha, sem mecanismo novo.

**4. Sem spec de mutante é aceitável?** Sim. O diff não cria nem muda guarda no código de controle, que é o que a spec cobre. A guarda exercitada já existia, e a troca à mão do item 1 mostra que os testes a pegam.

### Provas
Python 3.14.4, só os dois testes que o diff toca:

| Teste | Código | Pilha de 8 MiB | Pilha sem limite |
|---|---|---|---|
| deste head | deste head | 2 passam | 2 passam |
| da develop | deste head | não rodei | 2 falham |
| deste head | sem o `RecursionError` no `except` | 2 falham | 1 falha (`LimpaEspera`) |

Não rodei o módulo inteiro nem a suíte; ela é a do CI, em Python 3.12.

- ci: 738dbf38723e2cc74d7a0bfbf5766913cead474e verde
