---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-esparso
commit: 991f980e8566c10652a4a89525d416155c650a4d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, volta de versão com checkout esparso (PR 1784, E900.402)

- ci: 991f980e8566c10652a4a89525d416155c650a4d verde

Delta lido: `e7eb8ad9c2f8af87e8847cf4c7f8a18e0a4c9121..991f980e8566c10652a4a89525d416155c650a4d` (E900.395 e E900.399), só código, testes, specs e fragmento. O que o parecer anterior aprovou segue valendo.

## Achados
- A1 (recomendado) bin/forge-voltar-versao:103 · com nada a registrar e a pessoa numa branch cujo `.forge/` difere da `develop`, a troca de volta falha em silêncio: o projeto fica na branch `forge/voltar-<versão>` e a mensagem diz só que o plugin voltou. Conferir o código do `switch` e dizer em que branch ficou
- A2 (recomendado) bin/forge-voltar-versao:94 · sem o commit de antes (ponto sem `head_antes`, ou commit que sumiu desta cópia), a mensagem afirma que os arquivos não estavam salvos assim, quando o script não pôde conferir. Dizer isso num texto próprio

## Parecer
**Aprovado.** O bloqueante da rodada anterior está fechado e os dois achados novos são de mensagem, em casos raros.

afrouxamento real: não. Em relação à `develop`, nenhuma regra, trava ou guarda sai, e o registro da volta ficou mais restrito.

### Achados do parecer anterior
| Achado | Situação |
|---|---|
| A1, bloqueante: teste da guarda antiga | fechado: o teste afirma que a mensagem não cita o `local.md` (tests/test_atualizar_grava_git_neutro.py:524), e o job de mutação da spec v049 está verde |
| A2: CRLF gravado no git com `core.autocrlf` ligado depois | fechado: compara também sem os filtros |
| A3: teste do fim de linha não cobria o caso | fechado: usa um arquivo que só existiu com CRLF e confere o hash registrado |
| A4: a mensagem dizia "nunca esteve no git" | fechado em parte: o texto mudou, mas segue afirmando o que não foi conferido quando falta o commit de antes (A2 desta rodada) |

### Perguntas do brief
**A comparação com `head_antes` deixa entrar algo que a pessoa não queria?** Não achei caso. Só entra conteúdo igual ao que o commit de antes tinha no mesmo caminho. Mudança escondida ficou fora e citada, também quando o texto dela é igual a uma versão mais antiga do arquivo.

**Deixa de fora algo sem avisar?** Não: todo arquivo restaurado que não entra no registro é citado. Sem o commit de antes, nada entra e todos são citados. Conteúdo vindo de mesclagem entra sem aviso falso. O `forge atualizar` grava o `head_antes` desde que o ponto de retorno existe, então o ponto sem ele é exceção.

**A mensagem diz o que aconteceu com o arquivo?** Sim: que ele continua no computador e que recebeu a cópia de antes no lugar do que havia nele. É o que o script faz. As duas ressalvas são os achados acima.

**A guarda antiga segue provada?** Sim, pelo teste citado na tabela e pela mutação do CI.

### Sondas em repositório de brinquedo
| Caso | Resultado |
|---|---|
| outra branch, com o commit de antes | registra os 3 arquivos, sem aviso |
| outra branch, sem o commit de antes | nada registrado, os 5 arquivos citados, sai 0, fica na branch da volta (A1) |
| mudança escondida por `assume-unchanged` | fora do registro e citada; o resto entra |
| nome com acento, espaço e colchete | registra certo |

### Testes e CI
- `tests.test_voltar_versao_esparso` e `tests.test_atualizar_grava_git_neutro` no head: 46 testes, OK.
- CI do head: terminado e verde, com as 10 partes da suíte, a instalação, a catraca e a mutação das três specs do diff.
