---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-erros-p4
commit: 2bc083606baa7fb01c1253262496b9418d9be324
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 erros P4 (E14.1060, PR 1100)

- ci: 2bc083606baa7fb01c1253262496b9418d9be324 verde

Escopo: só o diff contra a develop (`scripts/promover-homolog.py`, 5 testes, 4 mutantes, ajustes em `test_qa_lote_l08` e `test_reval_delta`). Obrigação: regra 1 dos erros (portão da retro na promoção, E14.1058).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| retro completa passa e diz (dry-run e --conferir-ref) | RetroDosErros.test_retro_completa_passa_e_diz | retro presente, sem erro na janela | passou |
| sem retro, para antes do PR | RetroDosErros.test_sem_retro_a_release_para_antes_do_pr | arquivo ausente; zero chamadas ao gh | passou |
| erro da janela fora da retro para | RetroDosErros.test_erro_da_janela_fora_da_retro_para | retro incompleta | passou |
| sem versão nova, não pede retro | RetroDosErros.test_sem_versao_nova_nao_pede_retro | promoção sem release | passou |
| módulo ausente ou que cai: falha fechada | RetroDosErrosFalha.test_modulo_ausente_ou_que_cai_para | módulo ausente, exceção | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho df18e74d4170c63fc18f889b75165b59415416b6 --modulos test_promover_homolog` (saída 0):
```
vermelho: base=df18e74d4170 head=2bc083606baa módulos=test_promover_homolog (restrito por --modulos)
RetroDosErros.test_erro_da_janela_fora_da_retro_para · H=ok · B=falha · prova (asserção)
RetroDosErros.test_retro_completa_passa_e_diz · H=ok · B=falha · prova (asserção)
RetroDosErros.test_sem_retro_a_release_para_antes_do_pr · H=ok · B=falha · prova (asserção)
RetroDosErrosFalha.test_modulo_ausente_ou_que_cai_para · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=50; prova (API ausente)=1; prova (asserção)=3
```
`test_sem_versao_nova_nao_pede_retro` passa na base por desenho: é o teste de não regressão (promoção sem release não cobra retro).

## Mutantes
`bin/forge-mutante tests/mutantes/v048-erros-p4.json` (saída 0), rev=2bc083606baa:
```
M1 · morreu · scripts/promover-homolog.py:197
M2 · morreu · scripts/promover-homolog.py:196
M3 · morreu · scripts/promover-homolog.py:211
M4 · morreu · scripts/promover-homolog.py:292
```
`--cobertura --base df18e74d4170…`: a condição `if faltas:` (linha 197) sai "coberta, declarado, não provado" por M1, que morreu na rodada acima. Os 4 mutantes cobrem as 4 guardas do diff (dois pontos de chamada, falha fechada, retro incompleta).

## Ajustes nos testes antigos
- `test_qa_lote_l08.QaA9Promocao`: a asserção "HOME sem `.forge-contrib`" passou a "sem `.forge-contrib/docs/pedidos`". A premissa do teste (nenhum pedido de release) segue provada; a mudança é obrigatória porque o setUp agora grava a retro lá. Não afrouxa o que provava.
- `test_reval_delta`: só inclui `scripts/promover-homolog.py` na lista de citações conhecidas de `docs/retrospectivas/` (1 citação, na docstring); nenhuma asserção mudou.
- Local: `python3 -m unittest tests.test_qa_lote_l08.QaA9Promocao tests.test_reval_delta`: 12 testes, OK.

## CI
`gh pr checks 1100` no head: tudo pass (suíte 1/10 a 10/10, python 3.14, instalação, catraca, pareceres, passos); só `bateria (espera parecer)` pendente, que espera este parecer.
