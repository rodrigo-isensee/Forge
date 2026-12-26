---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-recusa-com-saida
commit: 032fa9acd517cf80630c77f10d580a2ae9482ddd
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052 E900.216 (a recusa do envio único diz como sair), PR 1772

- ci: 032fa9acd517cf80630c77f10d580a2ae9482ddd verde
Check-runs do head de código, todos concluídos em sucesso ou pulados, com as dez partes da suíte e a mutação das specs do diff.

## Achados

- A1 (recomendado) bin/forge-enviar-pareceres:31 · na sequência parada com conflito, o `--quit` sugerido também descarta os commits que faltavam; a frase só avisa isso na saída da marca `sequencer`, não na do cherry-pick ou revert.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.268: em cada operação, o comando dito encerra ou continua | sonda com operações paradas de verdade; `tests/test_pareceres_envio_unico.py` | seis marcas, sete saídas | passou |
| E900.268: nada é enviado nem mudado pela recusa | sonda (refs, HEAD e `status` iguais antes e depois); mesmo módulo | raiz com operação | passou |
| E900.268: sem operação, o envio segue igual | módulo inteiro no head, 34 testes | caminho feliz e recusas anteriores | passou |
| Clone e worktree, com espaço, apóstrofo e acento | sonda nas duas formas, `--raiz` relativa, comando rodado de outra pasta | caracteres especiais no caminho | passou |
| Os testes novos caem sem a mudança | `forge-testes --vermelho` | código da base | passou |

## Cenários e resultado real

Sonda em repositórios de brinquedo, git 2.53.0: o comando foi extraído da própria mensagem e executado.

| Operação parada | Comando dito | Resultado |
|---|---|---|
| cherry-pick com conflito, vazio, ou em sequência | `cherry-pick --quit` | marcas somem; arquivos e conflito ficam |
| revert com conflito, simples ou em sequência | `revert --quit` | idem |
| sequência sem `*_HEAD` (de cherry-pick e de revert) | `cherry-pick --quit` | encerra as duas |
| merge com conflito e `merge --no-commit` | `merge --continue` | conclui depois de resolvido |
| rebase com conflito (merge, `-i`, `--apply`, `pull --rebase`) | `rebase --continue` | conclui depois de resolvido |
| rebase parado por `--exec` que falha | `rebase --continue` | avança a cada volta até concluir |
| `rebase -r` com merge em conflito | `merge --continue`, depois `rebase --continue` | conclui em duas voltas |
| rebase que para em commit vazio | `cherry-pick --quit` e depois `rebase --continue`, conforme as marcas | conclui |
| `git am` e `git am -3` | `am --continue` | conclui depois de aplicado e adicionado |

`merge --squash` em conflito não deixa marca e segue como antes. Depois de um `--quit` com conflito, o índice continua sem resolução, como a frase diz.

## Vermelho antes do verde

```
vermelho: base=1fe388be065f head=b048eefcee85 módulos=test_pareceres_envio_unico (restrito por --modulos)
revertidos à base: bin/forge-enviar-pareceres, changelog.d/v052-envio-unico-recusa-com-saida.md, docs/reviews/v052-envio-unico-recusa-com-saida.md
mantidos no HEAD: tests/mutantes/v052-envio-unico-recusa-com-saida.json, tests/test_pareceres_envio_unico.py
contagem: não prova (passa na base)=24; prova (asserção)=10
```

O head `b048eefce` só acrescenta o parecer de review ao código de `032fa9acd`.

## Mutantes

Por ordem desta rodada, a mutação não foi rodada à mão: vale o check `mutação (specs do diff)` do head de código, em sucesso. Conferência da lista contra o diff, estática:

```
coberta · bin/forge-enviar-pareceres:95 · (três mutantes de tests/mutantes/v052-envio-unico-recusa-com-saida.json) · declarado, não provado
```

## Afrouxamento

Afrouxamento real: não. As marcas, a ordem delas e o ponto da recusa são os mesmos da develop; mudam o texto da mensagem, que deixa de sugerir o aborto, e a escolha da frase.
