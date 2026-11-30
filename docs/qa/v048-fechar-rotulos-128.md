---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-rotulos-128
commit: e7948ecb9f25edb9afd25f75b443141a1829e01d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-fechar-rotulos-128 (E14.568, 1ª rodada)

- ci: e7948ecb9f25edb9afd25f75b443141a1829e01d verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| FECHAR-ROTULOS-MERGE-BASE-128: 0 na versão, 1 fora, outro código (2, 128) vai ao "não li" com aviso no stderr e no corpo do PR da main | `test_merge_base_da_main_fora_de_0_e_1_cai_no_nao_li` (0, 1, 2, 128) | códigos 0/1 e logo fora (2, 128) | passou |
| Homolog com 128 (oid inexistente) vai ao "não li", não some | `test_pr_da_main_cita_os_itens_com_afrouxa_regra` (#914) | oid inexistente | passou |
| Linha sem oid/vazia não vira item | mesmo teste (#915) e M5 | linha vazia | passou |
| Valor esperado do teste existente corrigido (afirmava o defeito) | mesmo teste, falha na base | n/a | passou |

## Cenários e resultado real
- Diff lido: `bin/forge-fechar` (`na_versao`, `itens_com_rotulo`), `tests/test_fechar_corte.py`, specs de mutantes. Escopo confere com o brief.
- Vermelho antes do verde (`bin/forge-testes --vermelho e79af4490a9c --modulos test_fechar_corte`): `base=e79af4490a9c7ac213bb5a48ecf3380d797ca370 ... rev=e7948ecb9f25`; `test_merge_base_da_main_fora_de_0_e_1_cai_no_nao_li · H=ok · B=falha · prova (asserção)`; `test_pr_da_main_cita_os_itens_com_afrouxa_regra · H=ok · B=falha · prova (asserção)`; contagem: não prova (passa na base)=30; prova (asserção)=2.
- Local: `python3 -m unittest tests.test_fechar_corte tests.test_forge_fechar`: Ran 85 tests, OK.
- Mutantes (`--processos 2`): v048-fechar-rotulos-128 M1 a M7 todos `morreu`; v048-fechar-pr-main-rotulos (M2 e M3 realinhados, M1, M4, M5) todos `morreu`. Nenhum sobrevivente.
- `forge-mutante --cobertura --base e79af4490a9c`: `não coberto: bin/forge-fechar` (shell; vale a lista à mão, um mutante por linha de guarda mudada, conferida contra o diff: nenhuma sem mutante).
- Acessibilidade e E2E: n/a (ferramenta de linha de comando).

## Observação
O head remoto andou para 32cc6b69 só com `docs/security/` (parecer de segurança); o CI do e7948ecb terminou antes com CI e Catraca em success.
