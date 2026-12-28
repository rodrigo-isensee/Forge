---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-ensaio-pedido
commit: fe2856343fdff33883f947719f64c66b404e3c81
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: PR 1906, o ensaio decide pela resposta do forge-check (revalidação, E1.4317)

- ci: fe2856343fdff33883f947719f64c66b404e3c81 verde
  `gh pr checks 1906` nesse head: suíte (10 partes), mutação (as duas specs do diff), verificações longas, instalação e catraca verdes; `bateria (suíte verde, falta parecer)` à espera do parecer.

afrouxamento real: não · contra a `develop`, o ensaio só ganha uma recusa e a rodada real não muda. Contra o head do parecer anterior (`126f4b82`), a leitura ficou mais estreita: o código 1 só vale com a linha de resposta no começo, o código 2 só com o motivo de pedido sem item `C-n`, e outro código diferente de 0 recusa. O único aceite novo é o do pedido válido cujo texto cita a frase do erro, recusa que era indevida. Nenhuma asserção saiu.

## O que mudou desde o parecer anterior
`bin/forge-fechar` (a leitura da resposta), `bin/forge-testes` (o módulo sai da lista escrita à mão e entra pela descoberta automática e pelo `COBRE` do teste), o fragmento do changelog, as duas specs de mutantes e três testes novos.

## Critério → teste → resultado
Todos em `tests/test_fechar_dryrun_pedido.py`, com o `forge-check` real salvo onde o teste o troca.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Pedido certo passa o ensaio | `pedido_que_existe`, `criterio_ainda_sem_prova`, `slug_..._um_pedido_nos_briefs` | sem item `C-n`, critério sem prova, slug | passou |
| Nome da branch é recusado | `nome_da_branch_no_lugar_do_pedido` | nome com barra | passou |
| Caminho de arquivo é recusado | `caminho_do_arquivo_no_lugar_do_id` | caminho relativo | passou |
| Pedido inexistente é recusado | `pedido_que_nao_existe` | sem a branch local, nada escrito | passou |
| Rodada real não muda | `a_rodada_real_tambem_para` | n/a | passou |
| Slug: ensaio como o passo 1 | `slug_..._sem_brief_ou_com_dois`, `nome_errado_com_brief` | zero e dois pedidos | passou |
| O texto do pedido não decide (caso da segurança) | `criterio_que_cita_a_frase_do_erro` | frase do erro no critério | passou |
| O nome da pasta não decide (caso da segurança) | `pasta_recusada_com_o_nome_da_resposta` | pasta recusada com o texto da resposta | passou |
| A resposta vale no começo da linha e com o código dela | `resposta_so_vale_no_comeco_da_linha` | texto no meio da linha; código 3 | passou |

## Resultado real
No head, `python3 -m unittest tests.test_fechar_dryrun_pedido`: `Ran 17 tests`, `OK`. Carga da máquina no início: `27.29 25.24 23.71`.

Os três testes novos falham no head anterior (`bin/forge-testes --vermelho 126f4b82d34b16ecd5db0294eefeb47a984258a0 --modulos test_fechar_dryrun_pedido`, em cópias descartáveis):

```
vermelho: base=126f4b82d34b head=fe2856343fdf módulos=test_fechar_dryrun_pedido (restrito por --modulos)
revertidos à base: bin/forge-fechar, bin/forge-testes, changelog.d/v049-fechar-ensaio-pedido.md, docs/qa/v049-fechar-ensaio-pedido.md, docs/reviews/v049-fechar-ensaio-pedido.md, docs/security/v049-fechar-ensaio-pedido.md
mantidos no HEAD: tests/mutantes/v049-fechar-ensaio-pedido-2.json, tests/mutantes/v049-fechar-ensaio-pedido.json, tests/test_fechar_dryrun_pedido.py
test_criterio_que_cita_a_frase_do_erro_nao_recusa_o_pedido · H=ok · B=falha · prova (asserção)
test_pasta_recusada_com_o_nome_da_resposta_nao_passa · H=ok · B=falha · prova (asserção)
test_resposta_so_vale_no_comeco_da_linha_e_com_o_codigo_dela · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=14; prova (asserção)=3
```

Os 14 que passam na base guardam o comportamento que não podia mudar. Os casos do parecer anterior e os dois da segurança foram repetidos por esses testes. Não repetidos nesta volta: o caminho absoluto, o nome terminado em `.md` e a rodada real aceitando o slug com um pedido nos briefs, que passaram no head anterior. Uma sonda avulsa para eles foi recusada por um hook e não foi refeita por outro meio.

Por leitura, sem execução: a recusa da pasta passa por `nome_seguro`, que escapa a quebra de linha, então o nome de uma pasta não abre uma linha nova de resposta.

Mutação: a do CI, verde nas duas specs, sem repetição local por ordem do brief. `bin/forge-mutante --cobertura --base 126f4b82d34b16ecd5db0294eefeb47a984258a0` sai com 0; a única linha sem mutante é `bin/forge-fechar:2530`, a declaração de variáveis locais, que não decide nada.
