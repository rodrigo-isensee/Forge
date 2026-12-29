---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-simplifica-mutantes-texto
commit: 979d14a1812d7a4d58d8682c40136e21bcf962a5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, os textos do time dizem o que a ferramenta de mutação cobra (E900.624, PR 1932)

## Sondas

## Parecer
**Aprovado.** As quatro frases novas batem com o código das ferramentas, e as frases vizinhas encurtadas não perderam ordem. Só muda texto: dois agentes, uma skill e o fragmento do changelog.

afrouxamento real: não. O limite de 16 por spec é o que a ferramenta já aplica; o 8 do texto antigo só dizia quando abrir o segundo arquivo, e nada o cobrava. Segue um mutante por guarda, e a condição composta nova passa a pedir mais no texto, não menos. Nenhum trecho citado em `tests/config.json` sumiu dos três arquivos.

- ci: 979d14a1812d7a4d58d8682c40136e21bcf962a5 verde

### As quatro frases contra o código
| Frase nova | Onde a ferramenta cobra | Bate? |
|---|---|---|
| A checagem de cobertura não aceita SPEC | `bin/forge-mutante:2071`; executado com uma spec junto: recusa, rc 2 | Sim |
| Na entrega, a spec inteira; rodada com `--base` ou `--ids` é recusada | `bin/forge-check`, `motivo_da_mutacao`: recusa a rodada parcial e a dirigida | Sim |
| Condição nova com `and` ou `or`: um mutante por operando | `bin/forge-mutante`, `analisar_com_textos`: só Python, só condição sem par na base | Sim |
| Segunda spec só acima de 16 | `bin/forge-mutante:190` e `:451` | Sim |

O `--base <head aprovado>` continua na revalidação do QA e na volta do autor. Isso não contradiz a frase da entrega: uma é a rodada da volta, a outra é o log que a conferência lê.

### As frases encurtadas contra a versão antiga
| Arquivo | O que saiu | A ordem continua? |
|---|---|---|
| `agents/tech-lead.md` | "liste as linhas de guarda mudadas e" | Sim: declarar um mutante por linha de guarda mudada exige a lista |
| `agents/tech-lead.md` | "o que toca o diff" | Sim: "só no diff", "no shell tocado" e "do item" dizem o alcance de cada verificador |
| `agents/tech-lead.md` | "Teste com subprocesso limpa o ambiente e chama Python com `-I`" | Sim: "ambiente limpo e Python com `-I`" |
| `agents/tech-lead.md` | "teste que lê o texto da fonte"; "A lista do QA é a mesma" | Sim: mesmo sentido |
| `agents/qa-engineer.md` | "rode" a spec e cole a saída | Sim: o agente carrega a skill `qa-testing`, que mantém "O QA roda" a spec depois do commit "e cola a saída no parecer" |
| `agents/qa-engineer.md` | "-local, I5" virou "local" | Sim: saiu só a referência |
| os dois agentes | "vista aqui", na melhoria de fábrica | Sim: a ação e a skill são as mesmas |

### O que foi conferido
- Diff inteiro, palavra a palavra, contra o Base-sha.
- `tests/test_forge.py`, só as dez classes que leem agentes, skills, regras e tamanho dos textos: 31 testes verdes aqui. A suíte e a mutação são as do CI.
- Fragmento do changelog presente e fiel ao diff.

### Limite declarado
O efeito no comportamento dos agentes não foi medido. O PR diz isso, com a medida de 14 dias e o critério de reversão.
