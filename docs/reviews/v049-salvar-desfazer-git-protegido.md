---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-desfazer-git-protegido
commit: 7f6500b01200dd08f52510ed7db6584cc682dafd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049, salvar e desfazer com o git protegido (PR 1826, E1.4044)

Segunda rodada. Lido só o delta de `1e90805a0` a `7f6500b01`, por instância que não escreveu o código.

## Achados
- A4 (recomendado) bin/forge-desfazer:97 · Diz "Pronto" sem guardar nem mudar nada quando só o commit do aninhado mudou (preparado ou não) ou quando a pasta dele foi apagada: o git sai com 0 sem guardar. Igual na develop. Comparar `refs/stash` com `antes` também no rc=0 e explicar.
- A5 (recomendado) bin/forge-desfazer:20 · `estado` e `aninhados`, umas 24 linhas, estão iguais nos dois comandos, e cada ajuste exige editar e provar em dobro. Levar as duas para um arquivo comum em `bin/`.

## Sondas

## Parecer
Aprovado. A1, A2 e A3 da primeira rodada fecharam, e o delta não traz regressão nos casos sondados.

- ci: 7f6500b01200dd08f52510ed7db6584cc682dafd verde

| Achado anterior | Fechou? | Prova |
|---|---|---|
| A1: erro com aninhado e mudança preparada e desfeita | sim | Nas 3 variações: rc=0, "Pronto", um guardado novo e pasta limpa. No código anterior, as 3 davam rc=1 com o erro em inglês. |
| A2: lentidão em projeto grande | sim | 5 mil arquivos, 3 voltas: salvar de 1,7 a 2,1 s para 0,4 a 0,6 s; desfazer de 1,2 a 1,3 s para 0,5 a 0,6 s. Na develop, 0,3 a 0,4 s. |
| A3: teste que passava com o defeito | sim | Os dois testes do caso falham com o `forge-desfazer` anterior (`1 != 0`) e passam no atual. |

**O desfazer ainda pode dizer "Pronto" sem ter feito nada?** Sim, no A4. A conferência nova só vale quando o git sai com erro. Quando ele sai com 0 sem guardar nada, o "Pronto" continua saindo. Reproduzi em 5 situações: só o commit do aninhado mudou; o mesmo, com um guardado antigo; a mudança já preparada; a já preparada com `ignore=all`; e a pasta do aninhado apagada. Nas 5, a develop responde igual e nada se perde. Na segunda, a mensagem ainda indica o `--recuperar`, que traria o guardado antigo.

**Por que o A4 não bloqueia.** Já existia na develop, o PR não o piora e o parecer de QA registrou o primeiro caso como recomendado (A4 dele), fora da lista desta volta. O caso que era regressão, o `ignore=all` com commit novo no aninhado, foi corrigido: o último registro volta a ser desfeito.

**A premissa mudada de `test_troca_de_commit_do_aninhado_segue_salva` é correta.** O teste passou a ter também uma mudança preparada e desfeita. Antes, ele exigia que a troca de commit do aninhado, sozinha e com `ignore=all`, gerasse registro, e a develop não faz isso: responde "nada novo". Com outra mudança junto, a troca é gravada. O teste na forma atual passa também com o `forge-salvar` da develop, então fixa o comportamento de sempre. O caso da troca sozinha ganhou teste próprio.

**Sondas.** 18 estados do repositório, no salvar e no desfazer, em três versões: develop, antes da volta e agora. No salvar, a única diferença desta volta é o `ignore=all`, que voltou a ser igual à develop. No desfazer, são as variações do A1 (também com o commit do aninhado mudado) e o `ignore=all`.

**Testes.** As classes `SalvarProtegido` e `DesfazerProtegido` no head: 24 testes, OK. As 10 partes da suíte e as 4 specs de mutação do diff estão verdes no CI desse head.

**afrouxamento real: não.** Nenhuma regra, trava ou teste da fábrica sai ou enfraquece.

**Não verificado:** git diferente do 2.53.0. Os tempos são de máquina carregada: valem as proporções.
