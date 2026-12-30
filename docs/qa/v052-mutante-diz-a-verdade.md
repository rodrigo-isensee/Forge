---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-diz-a-verdade
commit: 7c3230e41007182ffc474f9cc80f0faec60a5200
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052 (mutante diz a verdade, PR 1989, E900.977)

Os consertos fazem o que prometem em repositório de brinquedo, develop (`2f3d3289`) e head lado a lado. A reprovação é por uma linha de guarda mudada sem mutante declarado; não há defeito de comportamento no que o diff mudou.

afrouxamento real: nenhum. Nos casos de `--base`, o head recusa o que a develop aceitava e nunca o contrário; o log de prova aceita o mesmo conjunto de textos; a análise da condição editada só pede mais. Uma isenta que a develop dava como velha passa a valer como isenta: o mesmo diff sem ela já passava na develop, então nada a mais é aceito.

- ci: 7c3230e41007182ffc474f9cc80f0faec60a5200 verde

Os pendentes eram `bateria (espera parecer)` e `catraca (espera rótulo)`. A mutação do diff é a do CI: os cinco `mutação (specs do diff)` passaram.

## Achados

- A1 (bloqueante) bin/forge-mutante:1732 · linha de guarda mudada (testes do par sozinho) sem mutante declarado; voltá-la a `m["testes"]` faz o brinquedo com `--base` sair 0 `morreu` em vez de 2 `inválido`. O teste do par de fora já a pega: falta declará-la em tests/mutantes/v052-mutante-diz-a-verdade.json

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| rodada normal igual | CT-01 | n/a | passou |
| conta de prontos é a verdadeira | CT-02 | mutante em curso no sinal | passou |
| sinal no começo, meio e fim: sem processo nem pasta | CT-03, CT-04 | antes do `try`, entre envios, limpeza | passou com um sinal; ver o limite abaixo |
| a mensagem diz o que fazer | CT-03, CT-06 | n/a | passou |
| `--base` não esconde o que a spec inteira acusa | CT-05 | equivalente, várias trocas | passou |
| log vazio ou cortado | CT-06 | vazio, cortado, outra branch, link | passou |
| leitura da condição editada | CT-07 | head pede mais | passou |
| specs no lugar | CT-08 | n/a | passou |
| um mutante por linha de guarda mudada | CT-09 | n/a | falhou (A1) |

## Cenários e resultado real
- CT-01: dois mutantes de brinquedo; develop e head saem 0 com as mesmas linhas, sem sobra.
- CT-02: sinal com o segundo mutante em curso (injetado): develop diz 2 de 2 prontos, head diz 1 de 2.
- CT-03, injetado. Na preparação (SIGTERM, SIGHUP, SIGINT): a develop deixa 1 pasta, não devolve os tratadores e não diz o motivo; o head deixa 0, devolve e manda rodar em primeiro plano ou com log e espera. Entre dois envios: o head sai limpo, e o SIGINT deixa de sair como exceção crua.
- CT-04, sinal real na linha de comando: 9 instantes para SIGTERM, SIGHUP e SIGINT, mais `--processos 2`, `--log` (o log fecha com `rc=143` e a rodada seguinte o reusa) e SIGINT ignorado por quem chamou (a rodada segue até o veredito). Nenhum processo sobrou; com um sinal só, nenhuma pasta sobrou no head.
- CT-05, com `--base`: equivalente falso, par que morre sozinho, controle vermelho em teste de fora e equivalente com teste vermelho de fora saem 0 na develop e 2 no head. Equivalente verdadeiro (0), duas trocas legítimas (0), trocas que sobrevivem (1) e troca simples cortada (1) saem iguais. Com `--processos 2`, o mesmo veredito.
- CT-06, com `--log`: vazio, cabeçalho cortado e binário saem 2 com o arquivo intacto; a develop diz que é de outra branch, o head manda apagar, e apagado a rodada sai 0. Outra branch e link simbólico: igual nos dois. Mesma branch: reusa.
- CT-07: casos de brinquedo na `--cobertura` e na função da catraca; a edição com nome ou número em comum segue coberta, e os demais casos o head trata com mais rigor.
- CT-08: `--conferir --base` sai 0; `--conferir --todas` na árvore do head dá a mesma saída (1200 linhas, saída 1) com a ferramenta da develop e a do head; `--cobertura --base` sai 0 (só vê condição, por isso não lista A1).
- CT-09: as demais linhas de guarda do diff têm mutante declarado; a do par sozinho em `par_que_nao_sobrevive` não tem.

## Vermelho antes do verde
`bin/forge-testes --vermelho 2f3d3289cb98e86fbebd967fcffc38f9522e83d3 --modulos test_mutante_diz_a_verdade`, saída 0:

```
vermelho: base=2f3d3289cb98 head=7c3230e41007 módulos=test_mutante_diz_a_verdade (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v052-mutante-diz-a-verdade.md
contagem: não prova (passa na base)=4; prova (asserção)=12
```

Nenhum caiu no head. Os 4 que passam na base guardam o que não pode mudar: edição com nome em comum, trocas que seguem sobrevivendo, log da mesma branch e Ctrl-C ignorado. A rodada local foi como root; o CI roda sem.

## Limite observado, anterior a este diff
Sinal que chega durante a própria limpeza final, ou um segundo sinal logo após o primeiro, ainda pode deixar a pasta temporária, na develop e no head. O bloco de limpeza não mudou nesta entrega; não entra em Achados.
