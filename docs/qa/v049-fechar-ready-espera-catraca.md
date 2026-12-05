---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-ready-espera-catraca
commit: 6772d1e5fb200b5f45f0be63904ab43febbaeeff
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (E1.361, PR 1207, entrega do E1.347)

Controle do merge na develop (`bin/forge-fechar`, passo 6): depois do `gh pr ready`, espera o check-run `catraca` de id maior que o lido antes do pronto ficar verde, no prazo do `--espera` contado do pronto, antes do `gh pr merge`. Diff lido contra a base 32df55bf: 8 arquivos, 1 de produção.

- ci: 6772d1e5fb200b5f45f0be63904ab43febbaeeff verde
- detalhe do ci: check-runs do sha lidos de novo: bateria, python 3.14, as 10 partes da suíte, instalação, teto de pulados, catraca e catraca (conferência) em success. A rodada 1 foi lida em 7fcee75af551 (CI verde na época); o sha que vale é o do commit: do frontmatter.
- suíte: o CI do PR, no mesmo sha (bateria, python 3.14, 10 partes, catraca e catraca (conferência) verdes; só `bateria (espera parecer)` pendente, do parecer); localmente só os afetados, um por vez.
- afetados locais: `python3 -m unittest tests.test_fechar_rascunho tests.test_forge_fechar tests.test_fechar_ready_espera_catraca` · Ran 78 tests · OK. `tests/test_fechar_faixas.py` não rodou local (defeito conhecido do bash 5.3.9, já na develop, fora deste PR).

## Vermelho antes do verde
```
vermelho: base=32df55bff752 head=7fcee75af551 módulos=test_fechar_ready_espera_catraca (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-ready-espera-catraca.md
test_catraca_nova_que_nao_aparece_para_ao_fim_da_espera_sem_merge · H=ok · B=falha · prova (asserção)
test_catraca_nova_reprovada_para_sem_merge · H=ok · B=falha · prova (asserção)
test_leitura_que_falha_depois_do_pronto_para_sem_merge · H=ok · B=falha · prova (asserção)
test_merge_espera_a_catraca_nova_do_pronto_ficar_verde · H=ok · B=falha · prova (asserção)
test_pr_ja_pronto_nao_espera_catraca_nova · H=ok · B=ok · não prova (passa na base)
test_pronto_com_erro_e_pr_ja_mesclado_nao_espera_catraca · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=2; prova (asserção)=4   rc=0
```
Os dois que passam na base são guardas de não regressão por desenho (o PR que não era rascunho e o pronto com erro já mesclado seguem sem espera); cada um tem mutante que o mata (M1 e M2/M3).

## Mutantes (um spec por vez, `--processos 1`)
```
forge-mutante: pedido=v049-fechar-ready-espera-catraca rev=7fcee75af551
M1 · morreu · bin/forge-fechar:2446 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M2 · morreu · bin/forge-fechar:2449
M3 · morreu · bin/forge-fechar:2450
M4 · morreu · bin/forge-fechar:1282
M5 · morreu · bin/forge-fechar:1283
M6 · morreu · bin/forge-fechar:1296
M7 · morreu · bin/forge-fechar:1299
rc=0
forge-mutante: pedido=v048-fechar-rele-pr rev=7fcee75af551   RP1 a RP8 · morreu · rc=0
forge-mutante: pedido=lote-unico-032-l02 rev=7fcee75af551    M1 a M4 · morreu · rc=0
```
Conferência da lista contra o diff: as linhas de guarda mudadas em `bin/forge-fechar` (se pre_rascunho, `pr ready` com releitura, `-n mesclado_por`, die da leitura, comparação de id `>`, `completed/*`, die do prazo) têm um mutante cada. Os dois specs realinhados só trocaram a âncora do trecho `de`, sem mudar o que cada mutante prova.

## Critério → teste → resultado
O pedido E1.347 não tem `CA-n`; os critérios são os do cartão, lidos da etapa.
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Merge só depois da catraca nova do pronto verde | `test_merge_espera_a_catraca_nova_do_pronto_ficar_verde` (903 velha verde, 904 rodando, 904 verde: 3 leituras, 1 merge preso ao head) | execução velha não libera; id igual ao de antes não conta (M5) | passou |
| Catraca nova em failure para sem merge | `test_catraca_nova_reprovada_para_sem_merge` | conclusão diferente de success | passou |
| Prazo vencido sem catraca nova para sem merge | `test_catraca_nova_que_nao_aparece_para_ao_fim_da_espera_sem_merge` (`--espera 0`, "lida: ausente") | prazo 0 | passou |
| Leitura que falha para sem merge | `test_leitura_que_falha_depois_do_pronto_para_sem_merge` (502; 3 tentativas do `ler`) | falha de leitura | passou |
| PR que já não era rascunho não espera | `test_pr_ja_pronto_nao_espera_catraca_nova` (sem `gh pr ready`, 1 merge) | ramo fora do rascunho | passou |
| Pronto com erro e PR já MERGED não espera nem mescla | `test_pronto_com_erro_e_pr_ja_mesclado_nao_espera_catraca` | releitura do FECHAR-RELE-PR-NO-ERRO | passou |
| Entre o pronto e o merge só entra a leitura dos check-runs | `test_fechar_rascunho` (assert realinhado, filtra `/check-runs?`) | ordem pronto, merge | passou |
| Fragmento do changelog | `changelog.d/v049-fechar-ready-espera-catraca.md` presente | n/a | passou |

## Cenários e resultado real
- Os testes novos reaproveitam o ambiente de `test_fechar` (repositório temporário, `gh` e `forge-check` falsos) e só estendem o `gh` falso com a marca do pronto e a sequência de leituras; a ancoragem por regex exige exatamente 1 trecho (falha alto se o `gh` falso mudar).
- Borda lida no código sem teste próprio: PR sem nenhuma catraca antes do pronto (`catraca_antes` vazio cai em 0 pelo valor padrão); qualquer catraca nova serve. Sem risco: é o mesmo ramo do teste da catraca ausente.
- `bin/forge-mutante` rodou sem o semáforo da máquina (indisponível no sandbox), em série e com a memória do contêiner lida antes (9,8 GB de 12).

## Rodada 2 (E1.371): delta 87a4044e..6772d1e5, volta do A1 da segurança

- ci: 6772d1e5fb200b5f45f0be63904ab43febbaeeff verde
- detalhe do ci: check-runs do sha: bateria python 3.14, as 10 partes da suíte, instalação, teto de pulados, catraca e catraca (conferência) em success. Os commits depois dele só trazem pareceres.
- Delta lido: `bin/forge-fechar` (duas linhas depois de `esperar_catraca_do_pronto`: `ler_pr_antes_do_merge` e `conferir_base_no_merge`, só se o PR não foi mesclado no pronto), 4 testes novos em `tests/test_fechar_ready_espera_catraca.py`, `tests/test_fechar_rascunho.py` (o filtro aceita a releitura `gh pr view`) e os mutantes M8 e M9. O que veio da develop no merge fica fora do domínio.
- Afetados locais: o vermelho abaixo rodou os dois módulos tocados no head, `H=ok` nos 13 testes. Suíte inteira: só o CI.

### Vermelho antes do verde
```
vermelho: base=87a4044eb3c9 head=a773829d4f41 módulos=test_fechar_ready_espera_catraca,test_fechar_rascunho (restrito por --modulos)
test_base_trocada_para_homolog_na_espera_do_pronto_para_sem_merge · H=ok · B=falha · prova (asserção)
test_base_trocada_para_main_na_espera_do_pronto_para_sem_merge · H=ok · B=falha · prova (asserção)
test_segundo_pr_do_head_na_espera_do_pronto_para_sem_merge · H=ok · B=falha · prova (asserção)
test_develop_andou_na_espera_do_pronto_para_sem_merge · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=9; prova (asserção)=4
```
Os 9 que passam na base são os da rodada 1 e os de `test_fechar_rascunho` (o filtro realinhado continua passando sem a releitura); nenhum é teste novo de regra.

### Mutantes (um spec por vez, `--processos 1`)
```
M8 · morreu · bin/forge-fechar:2452   (spec v049-fechar-ready-espera-catraca.json, --ids M8)
M9 · morreu · bin/forge-fechar:2453   (spec v049-fechar-ready-espera-catraca-2.json)
```
M8 é a releitura do PR (base, head, nome) e M9 a da base de `$alvo`; cada linha de guarda do delta tem um mutante. M1 a M7 não foram refeitos: o delta não toca as linhas deles. `--cobertura --base 87a4044e` não lista condição Python de `bin/forge-fechar` (é bash, coberto por M8 e M9).

### Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Base trocada para homolog durante a espera do pronto não mescla | `test_base_trocada_para_homolog_na_espera_do_pronto_para_sem_merge` | base diferente de develop | passou |
| Base trocada para main não mescla (R-MAIN) | `test_base_trocada_para_main_na_espera_do_pronto_para_sem_merge` | base main | passou |
| 2.º PR do mesmo head durante a espera não mescla | `test_segundo_pr_do_head_na_espera_do_pronto_para_sem_merge` | nome resolve para outro número | passou |
| Develop que andou durante a espera não mescla | `test_develop_andou_na_espera_do_pronto_para_sem_merge` | topo da base no servidor mudou | passou |
| Entre o pronto e o merge só leitura | `test_fechar_rascunho` (filtro aceita `gh pr view`) | ordem pronto, merge | passou |

Cada teste novo confere 2 leituras da catraca e nenhum merge, então a releitura feita antes da espera não o satisfaz.

Parecer: aprovado, sem achado.
