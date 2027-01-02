---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-doc-guarda-de-versao
commit: 024b96d3c15f2f97f38b27ac1bfa6cf9296568cf
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, PR 2105 (manual dos hooks, onde a guarda de versão procura a prova)

- ci: 024b96d3c15f2f97f38b27ac1bfa6cf9296568cf verde

Lido com `gh pr checks 2105`: as dez partes da suíte e os demais jobs concluídos e verdes (os de push na develop e a cobertura informativa saem pulados); pendentes só `pareceres` (falta o de QA) e `bateria (espera parecer)`.

afrouxamento real: não. O diff muda só uma frase de `docs/hooks.md` e acrescenta o fragmento do changelog; nenhum código, teste, regra ou configuração muda, e o texto novo descreve a busca que o código já faz.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.1842: a ferramenta procura a prova onde o manual diz | CT-01 a CT-11 | pasta que o texto inclui e pasta que ele não inclui | passou |
| E900.1842: com mais de um cache vale o mais grave | CT-12 | pares entre em dia, ilegível, uma correção e atrasada | passou |
| E900.1842: só os dois arquivos do item mudaram | `git diff --stat 5b1c87f5708f5a6fe8e0b1ea6711afa294481c67...HEAD` | n/a | passou |
| E900.1842: testes de documentação do CI verdes | `gh pr checks 2105` e `forge-check docs --base develop` | n/a | passou |

## Cenários e resultado real
Projetos de mentira em pasta vazia própria, cada um um repositório git novo, com o `forge-check pr` da cópia revisada (versão 0.51.4) e caches escritos à mão. "Bloqueia" é a mensagem de ferramenta atrás do repositório; "segue" é a conferência ir adiante (e parar depois por falta de parecer).

| Cenário | Onde está a prova | Esperado pelo texto | Obtido |
|---|---|---|---|
| CT-01 | nenhum cache | segue | segue |
| CT-02 | ao lado do `.forge/versao` | bloqueia | bloqueia |
| CT-03 | cópia principal, sem `.forge/versao` | bloqueia | bloqueia |
| CT-04 | cópia principal, conferindo de uma worktree | bloqueia | bloqueia |
| CT-05 | `<P>` com `.forge/versao` e cache, conferindo de `<P>/.forge/wt/<x>` | bloqueia | bloqueia |
| CT-06 | `<P>` só com o cache, conferindo do clone da área | bloqueia | bloqueia |
| CT-07 | `<P>`, conferindo de uma worktree do clone da área | bloqueia | bloqueia |
| CT-08 | primeira pasta com `.forge/versao` acima de um repositório interno | bloqueia | bloqueia |
| CT-09 | segunda pasta marcada acima (a primeira não tem cache) | segue | segue |
| CT-10 | pasta acima sem `.forge/versao` | segue | segue |
| CT-11 | pasta acima, clone fora de `.forge/wt` | segue | segue |
| CT-12 | dois caches, seis pares (`<P>` e clone) | o mais grave | o mais grave nos seis |

Resultado: 17 de 17 execuções como o texto promete (CT-12 conta seis). Lido no código, sem executar: o hook `parecer` usa a mesma função de avaliação (`hooks/parecer.py:927`).

PR só de texto: sem suíte, mutação ou vermelho antes do verde nesta máquina (não há teste novo).
