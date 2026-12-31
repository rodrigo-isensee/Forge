---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-diz-o-que-houve
commit: 705a5c7d6698aa7985e253419c99eba9e5391511
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, o fechamento diz o que houve (PR 1996, E900.1047)

- ci: 705a5c7d6698aa7985e253419c99eba9e5391511 verde

Revalidação sobre o delta desde `1ec2586877c2d357c2cee03521a7b7f3c6124c59`, aprovado antes (E900.1020). Lido antes do envio deste parecer: o único check pendente era `bateria (espera parecer)`.

afrouxamento real: não. O delta acrescenta paradas (PR fechado; na repetição, PR que não é o da 1.ª rodada ou juntado com outro head) e leituras de estado. O passo 6 só deixa de esperar, conferir a base e juntar quando o PR já é lido como MERGED com o head conferido e não há o que juntar; a conferência final de estado, head, base e commit de merge continua valendo.

## Achados

- A3 (recomendado) bin/forge-fechar:3250 · Outra sessão junta o PR durante o 2b da repetição: o head com a base sobe e o passo 3 para com rc 1 ("MERGED com outro head"), embora o PR tenha sido juntado com o head conferido antes. Não abre outro PR nem nega a junção; rodar de novo para no 2b.

## Situação dos achados anteriores
- A1 (junção de outra sessão durante o `gh pr ready` saía como "nada foi mesclado"): corrigido. No head, rc 0 e "já consta MERGED".
- A2 (parada do 2b na repetição dizia "nenhum PR foi aberto"): corrigido, com teste no módulo (conflito e patch mudado).

## Teste de negócio
A3: não (mensagem de ferramenta do time; não muda tela ou API de produto, acesso, dado pessoal nem regra de cálculo). Severidade baixa: janela estreita, mensagem sem afirmação falsa e nada juntado a mais; vira cartão.

## Critério → teste → resultado
"Lado a lado" é a mesma cena no código da develop e no do head, com repositório, remoto e `gh` descartáveis. O `gh` falso recusa a junção de PR fechado ou juntado, como o GitHub.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| PR juntado por outra sessão, em cada passo e na repetição | `OutraSessaoNoPasso6`, `MescladoPorOutraSessao`, cenas "junta" | cada leitura do `gh`, antes e depois da 1.ª junção recusada | passou; ver A3 |
| PR fechado por outra sessão | `PrDaPrimeiraRodada`, cenas "fecha" | antes e depois da 1.ª junção recusada, head já na base | passou |
| PR fechado e reaberto | cenas "reabre" | reaberto antes e depois da leitura que decide | passou |
| Head do PR trocado | `PrDaPrimeiraRodada`, cenas "troca" | cada leitura do head | passou: o head trocado nunca foi juntado |
| Nenhuma mensagem afirma o contrário do que houve | todas as cenas | estado ilegível, PR ainda não aberto | passou |
| Na repetição, só o PR da 1.ª rodada | `PrDaPrimeiraRodada` | outro PR aberto no lugar, opção interna sem número | passou: nenhum segundo PR criado |
| Fechamento comum sai igual | comparação de 5 rodadas | ensaio, rascunho, base já andada | passou |

## Cenários e resultado real

Módulo no head: `python3 -m unittest tests.test_fechar_diz_o_que_houve`: 46 testes, OK. A suíte inteira não foi rodada aqui: vale o CI do head.

Matriz: outra sessão age (junta, fecha, fecha e reabre, troca o head) na N-ésima chamada de cada leitura ou escrita no `gh` (lista de PRs, checks, rótulos, CI da base, leitura do PR antes da junção, check-runs, `pr ready`, estado de merge, junção), com a base andando na junção. Head: 108 cenas, 52 delas com a ação depois da 1.ª junção recusada. Develop: 52 cenas (não há repetição).

| Cenas | Develop | Head |
|---|---|---|
| junta | 6 cenas param com "nada foi mesclado" e o PR já MERGED | nenhuma nega a junção; a única parada é a do A3 |
| fecha | para sem juntar, em parte depois de gastar a espera do estado de merge | para na hora, "fechado sem junção" ou "não está mais aberto"; na própria junção, "o merge falhou" |
| fecha e reabre | para com "o merge falhou" | segue e junta, ou para sem juntar conforme a leitura que viu o fechamento |
| troca o head | para sem juntar | para sem juntar o head trocado, na 1.ª rodada e na repetição |

Duas cenas do head (fechar, ou fechar e reabrir, na 3.ª leitura do CI da base) foram descartadas: a ação cai depois da junção feita, e o GitHub não fecha PR juntado.

Fechamento comum, ensaio, base já andada, ensaio com base andada e rascunho: mesmo rc, mesmas escritas no `gh` e stderr igual; no stdout mudam o nome do log e, com a base andada, a posição da linha do merge limpo.

A frase "Base branch was modified" vem do `gh` falso; não foi provocada no GitHub.

## Vermelho antes do verde

`bin/forge-testes --vermelho 1ec2586877c2d357c2cee03521a7b7f3c6124c59 --modulos test_fechar_diz_o_que_houve`

```
vermelho: base=1ec2586877c2 head=705a5c7d6698 módulos=test_fechar_diz_o_que_houve (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-diz-o-que-houve.md, docs/qa/v052-fechar-diz-o-que-houve.md, docs/reviews/v052-fechar-diz-o-que-houve.md, docs/security/v052-fechar-diz-o-que-houve.md
contagem: não prova (passa na base)=28; prova (asserção)=18
```

Os que passam na base são os testes da rodada anterior e as guardas do que não devia mudar. Rodado como root.

## Mutação

Pelo brief, a mutação é a do CI: os dez jobs `mutação (specs do diff)` concluíram com `pass` no head. `bin/forge-mutante --cobertura --base 1ec2586877c2d357c2cee03521a7b7f3c6124c59`: as guardas mudadas aparecem como `coberta`; a única linha `texto sem mutante` é a mensagem da espera do rótulo. Conferi a lista contra o delta: nenhuma guarda sem mutante.
