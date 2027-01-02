---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-hook-conta-por-leitura
commit: e9489b1bd35ed4190bf73f5ad470548a545fcdbb
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2027-01-02
---
# QA: v052 E900.1844 (PR 2110), a conta das linhas de decisão em cada leitura do pedido

Aprovado. As edições que a conta nova quer recusar são recusadas, e não apareceu mudança antes recusada que passe a ser aceita.

afrouxamento real: não. No código, a condição nova só soma recusas (`or` no Edit e no MultiEdit, um `return True` antes da conta antiga no Write), e o diferencial abaixo não achou caso aceito que a base recusava.

- ci: e9489b1bd35ed4190bf73f5ad470548a545fcdbb verde

Lido pelo `gh pr checks 2110` neste head: fora os que esperam o parecer ou o rótulo, só sobram os pulados de push na develop e a cobertura informativa.

## Achados
- A1 (recomendado) hooks/conformidade.py:2258 · anterior a este PR (a base responde igual): em pedido com fim de linha do Windows, Edit ou MultiEdit de trecho com mais de uma linha, sem tocar decisão, é recusado como decisão escrita à mão. Vira cartão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.1844: a decisão conta em cada leitura, pelo Write, Edit e MultiEdit | `test_a_decisao_conta_em_cada_leitura`, `test_a_decisao_repetida_conta_cada_vez` | cada forma de decisão; linha repetida | passou; cai sem o conserto |
| E900.1844: edição que não muda decisão segue livre | `test_edicao_que_nao_muda_a_decisao_segue_livre` e as edições à mão abaixo | arquivo com fim de linha do Windows; linhas em branco | passou |
| E900.1844: citação da frase e valor que não é texto não contam | `test_citacao_da_frase_e_texto_ilegivel_nao_contam` | vazio e tipo errado | passou |
| Nada afrouxa | diferencial em processo contra a base | n/a | passou |
| Custo do hook dentro do teto | `test_corpus_nos_dois_hooks`, no CI | teto de passos e de subprocessos | passou |
| Toda linha de guarda mudada tem mutante | `--cobertura` e o job de mutação do CI | n/a | passou |

## Cenários e resultado real

### Vermelho antes do verde (rodado nesta cópia, sem commit)
`bin/forge-testes --vermelho a30a20df8647ae6b0fdc08a3fd3e117f5ea13da3 --modulos test_hook_conta_por_leitura`, rc=0:

```
vermelho: base=a30a20df8647 head=e9489b1bd35e módulos=test_hook_conta_por_leitura (restrito por --modulos)
revertidos à base: changelog.d/v052-hook-conta-por-leitura.md, hooks/conformidade.py
mantidos no HEAD: tests/mutantes/v052-hook-conta-por-leitura.json, tests/test_hook_conta_por_leitura.py
...test_a_decisao_conta_em_cada_leitura · H=ok · B=falha · prova (asserção)
...test_a_decisao_repetida_conta_cada_vez · H=ok · B=falha · prova (asserção)
...test_citacao_da_frase_e_texto_ilegivel_nao_contam · H=ok · B=erro · prova (API ausente)
...test_edicao_que_nao_muda_a_decisao_segue_livre · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=1; prova (API ausente)=1; prova (asserção)=2
```

O quarto teste guarda o que deve continuar aceito, então passar na base é o esperado. A rodada foi como root, como a ferramenta avisa.

### Edições do dia a dia, à mão, num pedido de mentira
O hook rodou como processo, na base e no HEAD, num projeto vazio do scratchpad. Cada mudança foi pelo Write, pelo Edit e pelo MultiEdit, com os dois tipos de fim de linha.

- Controles (tirar a decisão, mudar a decisão, colar texto nela, tirar a entrega conferida): 24 de 24 recusados no HEAD. Sem eles, um pedido de mentira montado errado dá "aceito" em tudo, como aconteceu na minha primeira montagem, descartada.
- Etapa nova, linha de histórico (no meio e no fim), texto comum, parágrafo e linha em branco antes da decisão, citação da frase: 42 casos. 31 aceitos. Os 11 recusados são recusados também pela base: 9 são o A1 e 2 (um por tipo de fim de linha) são o MultiEdit de linha em branco que também muda outra linha, fora da exceção das linhas em branco.
- Cópia do pedido v052 real (1,1 MB, 201 linhas de decisão; o original só foi lido): 18 casos. Os 12 aceitos são os nove com fim de linha simples e os três Write com fim de linha do Windows; os 6 recusados são o A1, iguais na base.

### Diferencial contra a base
57.824 mudanças geradas (Write e Edit), comparadas com o leitor de decisões do `forge-check` deste head:

- base recusava e o HEAD aceita: 0;
- o HEAD aceita e o leitor perde uma decisão: 0;
- recusa nova sem perda para o leitor: 0;
- recusa nova com perda para o leitor: 266 (a base aceitava as 266).

No Edit, o texto gravado é o do modelo de edição do próprio hook (`edicoes_em_ordem`), não o da ferramenta real.

### Mutantes
Lista conferida contra o diff: as linhas de guarda mudadas em `hooks/conformidade.py` (2054, 2133, 2134 e 2137) têm mutante, com um por operando no `or` novo. `bin/forge-mutante --cobertura --base a30a20df` deu `coberta` nas três condições que lista (2054, 2133 e 2137). Não rodei mutantes aqui. O job `mutação (specs do diff)` do run 53260692846, com `base=a30a20df8647ae6b0fdc08a3fd3e117f5ea13da3`, registrou os 10 como `morreu` (M1844A a M1844J; o M1844A por erro do teste sob o mutante, que passa sem ele). Nenhum sobrevivente.

### Custo do hook (pelo CI, sem medir aqui)
No run 53260692846, a parte 8/10 rodou `test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks` e terminou `Ran 1953 tests`, `OK`, 0 pulados. No Python 3.12 esse teste reprova acima de 6.816 subprocessos ou de 7.185.752 passos (`MEDIDA_DO_CORPUS`, com ruído zero e o ajuste pela profundidade do temporário). O CI não imprime o número medido; os tempos em texto de 1 MB do corpo do PR são do autor e não os repeti.

## Não verificado
- Suíte inteira nesta máquina: fica com o CI do head.
- A ferramenta Edit real sobre o arquivo: o hook foi exercitado pela entrada que ela mandaria.
