---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-nomes-em-lote
commit: 1a3ce35ed42363fb75b4d852bd18fab623755a3f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-24
---
# QA: v052, nomes dos pareceres conferidos em lote (E900.50, E900.58, PR 1740)

Aprovado, sem bloqueante. Na config padrão do git, a leitura no head dá a mesma saída da base, em muito menos tempo.

afrouxamento real: não. Nenhuma guarda sai nem muda: o lote só enche o cache que a leitura um a um já usava, e o que falha ou vem fora da forma não entra nele.

- ci: 1a3ce35ed42363fb75b4d852bd18fab623755a3f verde
Check-runs do próprio commit concluídos com sucesso (suíte, mutação das duas specs do diff, instalação, teto de pulados). A rodada do último commit da branch (3d8abc08, só pareceres) também terminou verde; pendentes só as esperas de parecer e de rótulo.

## Achados

- A1 (recomendado) bin/forge-check:3072 · com `diff.orderFile`, `diff.ignoreSubmodules=all` ou `diff.relative` (lido de subpasta) na config, o lote e a leitura um a um listam diferente; mesmo ponto do A1 do review, um cartão só.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Saída antes e depois idêntica no registro grande | comparação da base (9bf23f7b) com o head, por função, numa cópia só lida | mais de mil linhas conferidas, com repetidas e correções | passou (byte a byte) |
| Os segundos caem | a mesma comparação, com o relógio e a contagem de processos do git | primeira leitura, sem cache | passou |
| Falha do lote segue um a um com a mesma resposta | falha injetada no registro grande e `test_lote_que_falha_ou_estoura_o_tempo_nao_entra_e_a_leitura_segue_um_a_um` | código de erro, tempo estourado, saída cortada | passou |
| Cada guarda tem mutante que cai pelo motivo certo | leitura das duas specs contra o diff e os testes; rodada no CI | cada condição nova de `nomes_em_lote` | passou |
| O que o lote não lê segue pelo código de antes | repositórios descartáveis, com e sem o lote | objeto ausente, clone raso, tag, substituição, enxerto | passou |

## Medida no registro grande
Cópia do registro, só leitura do original. Função `conferidos_do_historico`, e `ultimos_do_historico` sobre ela, carregada da base e do head, cada uma em processo novo, contra o mesmo repositório.

| Repositório | Base | Head | Saída |
|---|---|---|---|
| cópia de revisão, 3 pares de rodadas | 14,9 a 19,9 s; 1334 processos do git | 0,59 a 1,01 s; 9 processos | idêntica nos 3 |
| segundo repositório, sem parte dos objetos, 1 par | 14,7 s; 1335 processos | 4,3 s; 402 processos | idêntica |

No segundo, o que sobra é o que o lote não lê e vai um a um, como antes. Janela de carga dos dois últimos pares (`cpu.stat`; sem `cpu.pressure`): das 15:13:05 às 15:13:46, `usage_usec` 524770071264 a 524932597239, `throttled_usec` 502767500333 a 503028087371; a máquina estava com carga, então os segundos valem como ordem de grandeza. A medida é da leitura, não do selo de volta inteiro.

## Falha do lote no registro grande
Com o `rev-list` ou o `diff-tree` dando código de erro, estourando o tempo ou (o `diff-tree`) devolvendo a saída pela metade, a saída foi idêntica à da base, com a leitura um a um inteira (1335 ou 1336 processos). Com o `rev-list` cortado pela metade e código 0, o lote cobre só o que veio e o resto vai um a um (673 processos), com a mesma saída.

## Repositórios descartáveis
- Iguais com e sem o lote: pai, árvore, subárvore ou blob apagado (ausente continua ilegível, nunca lista vazia), clone raso, tag anotada com o alvo repetido, `refs/replace`, enxerto, submódulo alterado, `.gitmodules` com `ignore = all`, `diff.renames`, `diff.noprefix`, `core.abbrev`, `log.showroot`.
- Diferentes: só as três configs do A1. Com `diff.orderFile` os nomes são os mesmos, noutra ordem; nas outras duas o lote lista o que a config da porcelana escondia.

## Mutantes, conferidos por leitura
São 16, em `tests/mutantes/v052-nomes-em-lote.json` e `tests/mutantes/v052-nomes-em-lote-2.json`. Cada um cai no teste declarado pelo motivo da sua guarda:
- chamada, filtro do que falta e mínimo de dois: a contagem ou a lista de processos do git muda;
- erro do `rev-list` e do `diff-tree`: as respostas falsas são bem formadas, então só o código impede a gravação;
- formato da linha, commit pedido, bloco de outro commit, começo por dois-pontos, fim e sobra: o cache deixa de ficar vazio, ou o controle positivo deixa de entrar;
- tempo estourado e bloco que não casa: o erro que a guarda evita sobe no teste (morte por erro, que é o defeito guardado);
- as duas opções do git: o commit ausente ou o commit sem mudança derruba o lote inteiro.

`bin/forge-mutante --cobertura --base 9bf23f7bd82905d3495fd6ae17dd1bd7689e807e`: 6 linhas de condição mudadas, todas `coberta`. A rodada dos mutantes é a do CI.

## Vermelho antes do verde
`bin/forge-testes --vermelho 9bf23f7bd82905d3495fd6ae17dd1bd7689e807e --modulos test_forge_check_git_em_lote`:

```
vermelho: base=9bf23f7bd829 head=3d8abc08b149 módulos=test_forge_check_git_em_lote (restrito por --modulos)
test_processos_do_git_iguais_com_3_e_com_30_linhas · H=ok · B=falha · prova (asserção)
test_o_lote_pede_so_o_que_falta_e_so_com_dois_ou_mais · H=ok · B=falha · prova (asserção)
test_linha_torta_do_rev_list_nao_entra · H=ok · B=erro · prova (API ausente)
test_lote_da_a_mesma_saida_e_so_guarda_commit_com_pai · H=ok · B=erro · prova (API ausente)
test_lote_que_falha_ou_estoura_o_tempo_nao_entra_e_a_leitura_segue_um_a_um · H=ok · B=erro · prova (API ausente)
test_resposta_torta_do_diff_tree_nao_entra · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=13; prova (API ausente)=4; prova (asserção)=2
```

Os 13 que passam na base são os testes que o módulo já tinha. Módulo no head: 19 testes, OK.

## Não verificado
Suíte inteira e rodada de mutantes aqui (lidas do CI); `forge-check pr` de ponta a ponta com as configs do A1; acessibilidade e E2E não se aplicam.
