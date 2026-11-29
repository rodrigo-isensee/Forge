---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-pelo-time
commit: 781c01b055a841dd97b864b4079ac3d5cac4d8ef
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 rótulo afrouxa-regra pelo time, delta da volta 1 (E14.299, PR 1000, head 781c01b0)

Delta desde e2d90cc6 (`forge-check parecer delta`): `changelog.d/`, ADR 0018, `docs/regras/R-LIMITES.md`, `conferencia-da-entrega.md`, `tests/config.json`, `tests/test_jarvis_rotulo_pelo_dono.py`. Sem código de `bin/`, `hooks/`, `.githooks/`: nenhum mutante a declarar. O A1 da 1ª rodada (frase de 58 palavras) está resolvido.

- ci: 781c01b055a841dd97b864b4079ac3d5cac4d8ef verde (`gh pr checks`: suíte 1/5 a 5/5, teto de pulados, instalação, verificações longas, pareceres e passos verdes; `bateria (pareceres)` e `catraca (espera rótulo)` também passam)

## Critério → teste → resultado
| Obrigação (decisão do dono de 29/11) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Exceção do time só depois do merge do cartão (R-LIMITES) | `test_regra_condiciona_a_excecao_ao_cartao_da_ferramenta` | texto exato da condição | passa; falha na base |
| Antes do cartão, a renovação segue com o dono em toda base | `test_renovacao_antes_do_cartao_segue_com_o_dono_em_toda_base` | sem `forge-check pr` na linha | passa; falha na base |
| Condição antes da regra; catraca da `main` não herda; R3 | `test_item_do_time_so_vale_depois_do_cartao` | ordem condição < regra | passa; falha na base |
| Primeira aplicação e renovação, três pareceres no head, mesmo sem segurança na classe | `test_item_do_time_cobre_aplicacao_e_renovacao_com_os_tres_pareceres` | `commit:` igual ao head; `main` nunca | passa; falha na base |
| Tipos citados = `EXIGIDOS` da ferramenta | `test_os_tres_tipos_citados_sao_os_exigidos_da_ferramenta` | lista exata | passa (guarda; passa também na base) |
| Emenda do ADR 0018 alinhada | `test_adr_alinha_a_emenda_a_decisao_de_29_11` | R1 espera o cartão | passa; falha na base |
| Parte da `main` inalterada | `RotuloNaMainSoDoDono` (2 testes) | frase da `main` | passa (já passava na base: guarda de regressão) |
| Frase no teto de 47 palavras | `test_metricas_texto` | `frase_max` 47 | passa |

## Execução
- `python3 -m unittest tests.test_metricas_texto tests.test_jarvis_rotulo_pelo_dono tests.test_orcamento_instrucao` · 21 testes, OK.
- Vermelho: `bin/forge-testes --vermelho e2d90cc68 --modulos test_jarvis_rotulo_pelo_dono` · `vermelho: base=e2d90cc688db head=781c01b055a8`; contagem: não prova (passa na base)=6; prova (asserção)=5 (os 5 testes novos da volta; os que passam na base são guardas da `main` e da ferramenta, ou herdados).
- Invariantes novas em `tests/config.json` (seis) conferidas contra os trechos do texto; as da `main` seguem intactas.
