---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-contador-zero
commit: 8e4f949e3ce2af6ce34d9d1ae87737cbaa6dfe52
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, contador de config do git sem zero à esquerda (E900.129, PR 1748)

## Achados

- A1 (recomendado) bin/forge-fechar:289 · a mensagem diz só "número de até 3 dígitos", e o `010` recusado cabe nessa descrição: quem a lê não vê o motivo. Dizer "de 0 a 999, sem zero à esquerda"; o trecho que os testes procuram, "GIT_CONFIG_COUNT do ambiente fora da forma", não muda.

## Parecer
Aprovado, sem bloqueante.

afrouxamento real: não. Comparei a expressão da develop com a nova em 30 mil valores (0 a 9999, puros e com um ou dois zeros à frente): nenhum recusado antes passa a ser aceito. Deixam de ser aceitos só os que têm zero à esquerda.

**A regra e o comentário estão claros e no lugar certo?** Sim. A conferência fica logo depois da função `git` e antes da primeira chamada dela, no mesmo ponto de antes. O comentário novo diz o motivo em uma linha, e ele confere com o código: o contador entra na conta do bash em `git_ambiente`. Só a mensagem ao usuário ficou para trás (A1).

**As duas specs antigas seguem provando a guarda delas?** Sim. Mudou só o texto procurado, para acompanhar a linha:
- `v048-fechar-git-neutro.json`, contador fora da forma: a troca continua sendo parar por seguir adiante, com a expressão intacta, e o teste declarado é o mesmo.
- `v049-fechar-faixas-locale.json`, dígito de outra escrita: a troca volta às faixas `[1-9]` e `[0-9]`. Na sonda em `en_US.UTF-8`, a expressão trocada aceita o U+0663 e a do PR o recusa; em `C`, as duas recusam. O teste cobre os dois locales, então o mutante cai no primeiro, pelo motivo que a guarda diz.

**O segundo mutante da spec nova, o que tira o `0` da expressão, cai pelo motivo certo?** Sim. Com a troca, só ausente, vazio e `0` passam a ser recusados; `1`, `10` e `100` seguem aceitos. O teste espera código 0 nesses três casos e recebe a parada do contador. O primeiro mutante, que volta à expressão antiga, aceita `00`, `01`, `08`, `010`, `077` e `000`, e o teste da recusa espera a parada em todos.

**Corpo do PR e fragmento dizem o que o código faz?** Sim: a forma aceita, a parada antes de qualquer git, os valores que seguem como antes e o que não foi verificado localmente. O fragmento está no tipo certo e o `CHANGELOG.md` não foi tocado.

**Testes rodados aqui:** os cinco testes do contador em `tests.test_fechar_git_neutro`, OK. Os mutantes não foram rodados aqui: a prova é a mutação do CI, verde nas três specs, e a análise acima é por leitura e pela sonda das expressões, que não executa o `forge-fechar`. Suíte lida do CI.

- ci: 8e4f949e3ce2af6ce34d9d1ae87737cbaa6dfe52 verde
