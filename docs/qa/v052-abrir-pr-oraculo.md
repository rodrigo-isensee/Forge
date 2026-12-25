---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-oraculo
commit: 77777175036280ed620215399d86d2d36a3b203d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052, o oráculo fora do brief barra a abertura do PR (PR 1751, E900.147)

- ci: 77777175036280ed620215399d86d2d36a3b203d verde

Afrouxamento real: não. Na comparação com a develop, a mudança só tira o oráculo dos arquivos sempre aceitos; nenhum arquivo antes recusado passa a ser aceito e nenhum teste saiu nem enfraqueceu.

## Achados

- A1 (recomendado) bin/forge-abrir-pr:169 · a falta do oráculo sai igual à dos outros arquivos: não diz que ele é do portão (por que outro teste passa) nem o remédio (brief que o declare). Sugestão: acrescentar isso à linha quando o nome for de oráculo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Oráculo fora do brief é falta e o gh não é chamado | `test_oraculo_fora_da_linha_sai_1_sem_gh`; sonda 1 | oráculo presente no head | passou |
| Outro teste fora do brief segue aceito | `test_oraculo_fora_do_brief_e_falta_e_outro_teste_nao`; sondas 1 e 2 | nome parecido, sem o sublinhado | passou |
| Oráculo declarado passa | `test_oraculo_declarado_no_brief_passa`; sondas 3 a 5 | caminho, glob, pasta, módulo no PQ | passou |
| Sem `--brief` nada muda | `test_sem_brief_o_diff_nao_e_conferido`; sonda 6 | oráculo e arquivo alheio no diff | passou |
| Testes novos falham sem o código | vermelho abaixo | n/a | passou |

## Respostas do brief
1. Quem abre entende a falta em parte: a saída 1 diz que nada foi criado, nomeia o arquivo e a linha `arquivos:`. Não diz por que esse teste é recusado nem o que fazer (A1).
2. Sim. Com vários arquivos juntos, só os oráculos não declarados e o arquivo alheio são acusados; os outros testes passam. Declarado um de dois oráculos, só o outro é acusado.
3. Sim. A conferência do brief só roda com `--brief`, e a sonda sem ele abriu o rascunho no gh falso.
4. Os dois de recusa falham sem o código; o de oráculo declarado passa na base, como se espera de quem guarda o caminho aceito.

## Cenários e resultado real
Sondas em repositório de brinquedo, com o gh falso dos testes (nenhum PR aberto); 8 cenários, `Ran 8 tests in 22.785s` / `OK`.

| Sonda | Cenário | Saída | Chamadas ao gh |
|---|---|---|---|
| 1 | dois oráculos, três outros testes e um arquivo alheio, nada declarado | 1: acusa os dois oráculos e o alheio | 0 |
| 2 | um oráculo declarado, outro não | 1: acusa só o não declarado | 0 |
| 3 | declarado por glob | 0 | 1 |
| 4 | declarado por pasta `tests/` | 0 | 1 |
| 5 | declarado só pelo módulo no PQ | 0 | 1 |
| 6 | sem `--brief` | 0 | 1 |
| 7 | oráculo que está na base, apagado na branch | 1: acusa | 0 |
| 8 | oráculo que chega só pelo merge da base | 0 | 1 |

Vermelho antes do verde (`forge-testes --vermelho be2b8b3827ec5d961239712f8e574a3a7d721507 --modulos test_forge_abrir_pr`, `rc=0`):

```
vermelho: base=be2b8b3827ec head=777771750362 módulos=test_forge_abrir_pr (restrito por --modulos)
revertidos à base: bin/forge-abrir-pr, changelog.d/v052-abrir-pr-oraculo.md
tests.test_forge_abrir_pr.ArquivosDoBrief.test_oraculo_fora_da_linha_sai_1_sem_gh · H=ok · B=falha · prova (asserção)
tests.test_forge_abrir_pr.ForaDoBriefDireto.test_oraculo_fora_do_brief_e_falta_e_outro_teste_nao · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=56; prova (asserção)=2
```

Mutantes: pela ordem do brief, a prova é a mutação do CI, verde nas duas specs do diff (`tests/mutantes/v052-abrir-pr-oraculo.json` e `tests/mutantes/v048-abrir-pr-arquivos.json`); o log do job não foi lido. A única linha de guarda mudada (bin/forge-abrir-pr:167) tem mutante nos dois sentidos, e `forge-mutante --cobertura --base be2b8b3827ec5d961239712f8e574a3a7d721507` saiu com 0.

CI no head revisado: check-runs todos com sucesso ou pulados, conferidos depois de outros pareceres entrarem na branch.

## Observação de alcance
Vale para o brief dado em `--brief`: diferente da conferência da entrega na etapa de código, a abertura não une o escopo de briefs anteriores da branch. Isso já valia para os demais arquivos e não muda neste PR.
