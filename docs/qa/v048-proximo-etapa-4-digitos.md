---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-proximo-etapa-4-digitos
commit: 567e42d5f745cf8a959ab394bef4faa1d1114bb7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 · etapa com até 5 dígitos no <m> (E14.1245)

- ci: 567e42d5f745cf8a959ab394bef4faa1d1114bb7 verde

`gh pr checks 1126`: suíte 1/10 a 10/10, instalação, python 3.14, passos, pareceres e verificações longas passam; só `bateria (espera parecer)` e `catraca (espera rótulo)` esperam, como previsto.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E14.1235 aceito | `ProximoPorEtapa.test_etapa_com_4_e_5_digitos_no_m_esta_na_forma` | 4 dígitos no `<m>` | passou |
| E1.12345 na forma, fora do pedido (rc 2, "não verificável") | idem | 5 dígitos, máximo | passou |
| 6 dígitos barrado | `test_etapa_fora_da_forma_ou_do_pedido_rc_2` (E1.123456) | logo acima do máximo | passou |
| E1000.1 barrado | idem | `<n>` com 4 dígitos | passou |
| `E1.` barrado | idem | `<m>` vazio | passou |
| quebra de linha (`E1.1234\n`) barrada | idem | `fullmatch` sem `$` frouxo | passou |
| Cobre com 4 dígitos acha o brief | `ProximoDoItem.test_cobre_com_4_digitos_no_m_acha_o_brief_do_item` | 4 dígitos no `Cobre:` | passou |
| Cobre com 6 dígitos não acha o brief (cai em GERAR) | idem | 6 dígitos no `Cobre:` | passou |

## Execução
- Local: `python3 -m unittest tests.test_proximo.ProximoPorEtapa tests.test_proximo.ProximoDoItem` -> 12 testes, OK.
- Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_proximo`): os 3 testes novos ou alterados provam por asserção (H=ok, B=falha): `test_cobre_com_4_digitos_no_m_acha_o_brief_do_item`, `test_etapa_com_4_e_5_digitos_no_m_esta_na_forma`, `test_etapa_fora_da_forma_ou_do_pedido_rc_2`. Contagem: não prova (passa na base)=23; prova (asserção)=3.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-proximo-etapa-4-digitos.json`, rev=567e42d5f745):
  - M1 · morreu · bin/forge-check:9063
  - M2 · morreu · bin/forge-check:9063
- Cobertura (`bin/forge-mutante --cobertura --base 8f47a94960c18f8d04b50b7fd7d51d74e6c32624`): nenhuma condição mudada sem mutante. `base=8f47a94960c18f8d04b50b7fd7d51d74e6c32624 mb=8f47a94960c18f8d04b50b7fd7d51d74e6c32624 rev=567e42d5f745cf8a959ab394bef4faa1d1114bb7`.
- A mensagem de erro e o `--help` ganharam o novo texto; o teste confere a mensagem exata.
- Observação: o `forge-check` vigente (0.48.4) ainda recusa `E14.1245`; é esperado até a versão com este PR chegar.
