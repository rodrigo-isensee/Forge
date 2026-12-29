---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-prazo
commit: 6d3e40f8aab29da62dfdba342e3126d789e0b115
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, E1.4338 (PR 1913)

Aprovado, sem achado. O estouro do prazo na conferência de mutantes é sempre falta: o comando sai com 1, o `gh` não é chamado e nada da exceção aparece na tela.

Gatilhos: nenhum da `R-SEGURANCA`; revisado a pedido, por mexer na ferramenta que confere a entrega antes de abrir o PR (`bin/forge-abrir-pr`).

- ci: 6d3e40f8aab29da62dfdba342e3126d789e0b115 verde

## Achados

## Sondas

## O que foi conferido

| Requisito | Evidência | Resultado |
|---|---|---|
| Estouro não vira conferência feita | `bin/forge-abrir-pr:81` e `:82` | devolve uma falta, nunca lista vazia |
| Estouro não chega ao `gh` | a falta entra na lista do `main`, que sai com 1 antes da única chamada, em `:338` | nenhuma chamada nos testes de estouro |
| Nada da exceção sai na tela | `:81`: a exceção nem recebe nome; `:82`: texto fixo mais a constante | saída igual com saída parcial ausente, em bytes, cortada ou com caractere de controle |
| Só o estouro é tratado | `:81` captura só o tipo do prazo | outro erro na chamada sobe, sem chegar ao `gh` |
| As outras conferências seguem | o `main` não mudou | as faltas delas aparecem junto |
| Prazo fixo | `:61`, usado em `:80` e `:82` | 300 s, como antes; variável de ambiente de mesmo nome não o muda |
| Ajuda | `:62` e `:258` | avisa a duração e manda ver se o PR já existe antes de repetir; não sugere atalho |

## Há afrouxamento real de controle?
**afrouxamento real: não.** Antes, o estouro já impedia o PR, por uma exceção sem tratamento; agora impede por uma falta legível. O prazo é o mesmo, não há opção para pular a conferência, e os caminhos em que ela termina, com ou sem falta, não mudaram. Nenhum teste existente foi alterado.

## Provas
- `tests.test_forge_abrir_pr_prazo`: 9 testes, `OK`, na cópia de revisão.
- Sonda própria, com processos reais e prazo de 1 s, chamando `conferir_mutantes` direto:

| Conferência falsa | Resultado |
|---|---|
| Não imprime nada e passa do prazo | só a falta do prazo |
| Imprime a frase de aprovação e passa do prazo | só a falta do prazo |
| Imprime texto cortado e caractere de controle e passa do prazo | só a falta do prazo |
| Sai com 0, mas outro processo segura a saída até o prazo | só a falta do prazo |
| Termina com 0 | nenhuma falta, como antes |
| Termina com 1 | as faltas de antes |

- Suíte e mutação: as do CI, verdes no commit revisado.

## Riscos aceitos e ferramentas
- Riscos aceitos: nenhum.
- O estouro com a conferência real por 300 s não foi reproduzido; as sondas usam prazo curto.
- Leitura do código, teste do PR e sonda local. Nenhuma varredura extra: o diff não traz dependência, segredo nem workflow.
