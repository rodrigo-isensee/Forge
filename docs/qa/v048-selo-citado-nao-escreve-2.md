---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-selo-citado-nao-escreve-2
commit: 4fc58df3480d93601872273cb0d4f054665ca006
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048-selo-citado-nao-escreve-2 (E14.726, PR 1054, 1.ª rodada)

- ci: 4fc58df3480d93601872273cb0d4f054665ca006 verde

CI do head (`gh pr checks 1054`): suíte 3.12 partes 1 a 5, bateria 3.14, verificações longas, instalação, passos, pareceres e árvore já provada: pass. Fora o que PARECER-LE-O-CI exclui (`catraca`, `bateria`): a `catraca (conferência)` falha por R-CONTRIB (PR sem "Projeto de origem" e "Como medir"), texto do PR, não código (A1).

## Achados
- A1 (recomendado) bin/forge-check:9338 · o corpo do PR 1054 não tem as seções Projeto de origem e Como medir (R-CONTRIB); a catraca (conferência) falhou por isso. O tech-lead completa o corpo antes do merge; o rótulo afrouxa-regra segue com o dono.

## Critério → teste → resultado
| Critério (E14.726) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A linha igual à etapa do pedido sai da escrita | `test_etapa_com_o_texto_do_pedido_nao_barra_o_selo` | cópia fiel com caminho protegido em crases | passou (rc 0, `escrita: ok "bin/app"`) |
| A K-252 do `brief gerar` sai da escrita | `test_k252_gerado_pelo_brief_gerar_nao_barra_o_selo` | linha de `LINHA_DO_GITHOOKS` | passou |
| Nunca pelo formato (outro texto, etapa inexistente, aspas gulosas, achado e sonda forjados) | `test_linha_com_o_formato_e_outro_texto_segue_barrada` (5 subtestes) | texto diferente, E9.9, aspas gulosas, sem Volta-de | passou (rc 1, `escrita: barrada`) |
| K-252 alterada segue barrada | `test_k252_alterada_segue_barrada` | uma palavra trocada | passou |

## Achados das três revisões do PR 1043
- Review A1, QA A2 e segurança A1 (isenção pelo formato, aspas gulosas): fechados; só a linha inteira igual (`linha.rstrip("\n") in sondas`) sai da escrita, e o teste do formato com 5 casos barra todos.
- Review A2 (achado e sonda isentos sem origem): o diff não traz isenção nova de achado nem de sonda; seguem isentos só relidos do parecer (`sondas_conferidas`, sem mudança). S2 e S3 barradas no teste.
- QA A1 (decisão do recomendado some): o código causador não veio; `sem_texto_de_achado` intacto no diff.
- QA A3 (teste sem rc): os 4 testes afirmam rc e `escrita: barrada` ou `escrita: ok`.

## Leitura do código
`conferir_brief` soma `linhas_citadas(pedido["etapas"])` a `sondas` só dentro dessa função (a linha 9424 não alcança `conferir_citacoes` nem `travas_dos_evals`, que recebem as `sondas` da volta). A linha idêntica de uma etapa existente do pedido é isenta por desenho: o texto vem do pedido, do dono.

## Execução
- `python3 -m unittest tests.test_brief_sonda_escrita`: 17 testes, OK (13 herdados e 4 novos).
- Vermelho: `bin/forge-testes --vermelho cb885d9a5bdbceadc68359a625a458e51c2d0741 --modulos tests.test_brief_sonda_escrita`: `contagem: não prova (passa na base)=15; prova (asserção)=2` (etapa e K-252 provam; os demais guardam regressão e passam na base por desenho).

## Mutantes
`bin/forge-mutante tests/mutantes/v048-selo-citado-nao-escreve-2.json`:
```
forge-mutante: pedido=v048-selo-citado-nao-escreve-2 rev=4fc58df3480d spec=d0be40229b740c7a3ef2d36ad7ddbcb5153cc607c55db0053f029abfaa0c2282
M1 · morreu · bin/forge-check:9348
M2 · morreu · bin/forge-check:9348
M3 · morreu · bin/forge-check:9341
M4 · morreu · bin/forge-check:9341
M5 · morreu · bin/forge-check:9424
```
`bin/forge-mutante --cobertura --base cb885d9a5bdbceadc68359a625a458e51c2d0741`: `coberta · bin/forge-check:9348 · M1, M2 · declarado, não provado`; nenhuma linha de guarda mudada sem mutante.
