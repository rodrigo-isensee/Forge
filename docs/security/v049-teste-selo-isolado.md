---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-selo-isolado
commit: 88a1b94cedb24b7729acad56ac35d3b4028440d7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, o teste do selo roda com o interpretador isolado (PR 1900, E1.4264)

**Aprovado, sem achado.** O teste do selo e da entrega não carrega mais módulo da pasta de quem o roda e continua exercitando a ferramenta e o hook reais. O diff só toca `tests/test_selo_e_entrega.py` e o fragmento do changelog.

- ci: 88a1b94cedb24b7729acad56ac35d3b4028440d7 verde

afrouxamento real: não. Nenhuma asserção, recusa, limite ou teste saiu. O diff acrescenta um teste e a opção de isolamento em duas chamadas do apoio (`tests/test_selo_e_entrega.py:95` e `:632`). `hooks/`, `bin/` e `tests/config.json` não mudam. O rótulo `afrouxa-regra`, posto pela conta do dono, não corresponde a controle mais fraco.

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; o parecer é exigido em todo PR fora da promoção (`forge-check classe`: T).

## Achados

## Sondas

## O que foi conferido

**O teste exercita o código real.** O isolamento muda só de onde o interpretador aceita módulos. Os alvos seguem sendo `bin/forge-check` e `hooks/agentes.py` da própria árvore. Sondas numa cópia descartável do head, uma troca por vez:

| Troca | Testes rodados | Resultado |
|---|---|---|
| nenhuma | dois da classe `Hook` | passam |
| sem o isolamento em `rodar` (`:95`) | o teste novo | falha nos dois casos (caminho de módulos e pasta corrente) |
| defeito na ferramenta: brief sem selo passa (`bin/forge-check:12906`) | brief selado e intacto | falha, como deve |
| defeito no hook: disparo sem brief passa (`hooks/agentes.py:1424`) | disparo sem brief | falha, como deve |
| sem o isolamento em `lancar` (`:632`) | dois da classe `Hook` | passam: essa opção não tem teste que a prenda, como o autor declarou |

A última linha não é achado: sem a opção, nenhum controle do Forge muda.

**O isolamento não esconde defeito dos dois.**
- Hook: a sessão o lança ignorando as variáveis do interpretador e a pasta de módulos do usuário (`hooks/hooks.json`), e a pasta `hooks/` entra na busca de módulos. O apoio agora faz o mesmo; antes, aceitava também a pasta corrente, o que a sessão não faz.
- Ferramenta: isolada, ela não recebe `bin/` na busca automaticamente, então um módulo vizinho mal localizado falharia no teste. O inverso, um vizinho com nome de módulo da biblioteca padrão, passaria sem ser visto; hoje não há nenhum em `bin/` nem em `hooks/`.

**Os dois subprocessos sem isolamento (`bin/forge-check:7477` e `:13448`, fora do diff): não exploráveis.** Os dois reabrem a própria ferramenta pelo caminho absoluto, sem shell. Para injetar um módulo é preciso controlar as variáveis de ambiente de quem a chama. Quem controla isso já executa código como o mesmo usuário, e a ferramenta que abre o subprocesso, chamada pelo nome, já leu as mesmas variáveis. Não há ganho de privilégio.
- `:7477` corrige o brief reprovado e roda na pasta corrente de quem chamou.
- `:13448` roda na pasta da branch, mas só com uma entrada vazia no caminho de módulos essa pasta entraria na busca. Esse comando já existe para rodar os testes da própria branch, e no Forge a conferência usa o CI no lugar dele (`:13702`).
- Das chamadas isoladas à ferramenta achadas em `bin/`, `hooks/` e `scripts/`, só a de `bin/forge_comparar.py:358` usa a conferência da entrega, e ela passa um ambiente filtrado (`:60`), sem as variáveis do interpretador.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a classe de teste nova (1 teste, passa) e as sondas da tabela. O módulo inteiro não foi rodado aqui; a suíte e a mutação são as do CI. Faltam no PATH `gitleaks` e `semgrep` (lacuna); o diff não traz segredo, dependência nem workflow.
