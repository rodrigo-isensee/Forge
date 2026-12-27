---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-desfazer-git-protegido
commit: 6cdd603667dd6bbd9349cfb9be676cf38e4aec74
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049, salvar e desfazer com o git protegido (PR 1826, E1.4052)

Terceira rodada. Lido só o delta de `7f6500b01` a `6cdd60366`, por instância que não escreveu o código.

## Achados
- A6 (recomendado) bin/forge-desfazer:102 · Resto do A4: com repositório à parte ainda não registrado (`?? outro/`), o git cria um guardado vazio, a pasta não muda e sai "Pronto". Igual na develop. Conferir também se a pasta ficou limpa quando o git sai com 0.
- A7 (recomendado) changelog.d/v049-salvar-desfazer-git-protegido.md:2 · Falta o ponto em "segue ignorado A leitura do estado". O texto vai para as notas da versão.

## Sondas

## Parecer
Aprovado. O delta corrige as 5 situações do A4 e não traz regressão nos casos sondados. Sobra um caso vizinho, o A6, que já existe na develop e não perde nada.

- ci: 6cdd603667dd6bbd9349cfb9be676cf38e4aec74 verde

**O A4 fechou?** Nas 5 situações relatadas, sim. Nelas, a develop e o código anterior dizem "Pronto" com a pasta e o guardado iguais aos de antes; o atual sai com 1, explica e não mexe em nada:

| Situação | Antes | Agora |
|---|---|---|
| só o commit do aninhado mudou | "Pronto", nada feito | rc=1, "não guardei nada" |
| o mesmo, com um guardado antigo | "Pronto", e mandava recuperar o antigo | rc=1, sem citar o antigo |
| a mudança do aninhado já preparada | "Pronto", nada feito | rc=1, "não guardei nada" |
| a já preparada, com `ignore=all` | "Pronto", nada feito | rc=1, "não guardei nada" |
| a pasta do aninhado apagada | "Pronto", nada feito | rc=1, "não guardei nada" |

**O "nunca" ainda não vale por inteiro (A6).** A conferência compara o guardado de antes com o de depois. Com um repositório à parte que o projeto ainda não registrou, com ou sem commit, o git cria um guardado sem nenhum arquivo. O guardado muda, a pasta segue com `?? outro/` e o comando diz "Pronto". Não bloqueia pelo mesmo critério do A4: é igual na develop, nada se perde e o PR não o piora. A frase do fragmento e do corpo do PR, "só diz Pronto quando guardou ou desfez algo", não vale nesse caso.

**A mensagem de falha basta?** Sim, para quem segue o conselho. Ela diz que nada mudou, a quem pedir ajuda e que comando mostra o motivo. Provoquei 4 falhas de leitura: `.gitmodules` quebrado na pasta, o mesmo já registrado, configuração inválida e índice estragado. Nas 4, o `git status` mostrou a causa, e nas de configuração também o arquivo e a linha. O limite: a pista do `.gitmodules` só acerta nas duas primeiras, mas vem como "pode ser". No índice estragado, o `forge salvar` para antes, com a linha do git em inglês, num trecho que este delta não muda.

Parar é melhor que o comportamento anterior: com a configuração inválida e um arquivo mudado, a develop tratava a pasta como limpa, desfazia o último registro e enviava.

**A premissa mudada de `test_guarda_sem_nada_a_gravar_nao_abre_o_aninhado` é correta.** O fim do teste exigia sucesso com só o commit do aninhado mudado, que é o próprio A4. Agora exige a explicação, a saída 1, o guardado antigo intacto e o aninhado sem abrir. O resto do teste não mudou.

**O A5 saiu desta entrega** e está registrado em ideias, com a repetição das duas funções. Não o repito como achado.

**Seguir o conselho da mensagem nova.** Com só o commit do aninhado mudado, `forge salvar` registra a mudança e o `forge desfazer` seguinte desfaz esse registro. Um terceiro volta a parar com a mesma explicação, porque o aninhado segue no commit novo. A pessoa não é enganada, e o registro mais antigo só é alcançado depois de cuidar do aninhado.

**Sondas.** 25 estados do repositório no desfazer, em três versões: develop, antes da volta e agora. As diferenças desta volta são as 5 do A4 e as falhas de leitura, que agora param.

**Testes.** As classes `SalvarProtegido` e `DesfazerProtegido` no head: 31 testes, OK. `shellcheck` limpo nos dois comandos. No CI desse head, as 10 partes da suíte e as 6 specs de mutação do diff estão verdes; falta só a etapa que espera o parecer.

**afrouxamento real: não.** Nenhuma regra, trava ou teste da fábrica sai ou enfraquece.

**Não verificado:** git diferente do 2.53.0.
