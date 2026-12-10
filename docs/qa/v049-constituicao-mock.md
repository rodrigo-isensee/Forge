---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-constituicao-mock
commit: c5ada76e358cc3ec9a541516f59188264002ee18
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 (cartão J1, portão de mock no contrato mudado)

- ci: c5ada76e358cc3ec9a541516f59188264002ee18 verde

## Achados
- A1 (recomendado) tests/test_constituicao_mock_contrato.py:42 · test_ataque1_o_corte_e_pela_secao só exercita o helper `secao` do próprio teste e passa na base; ataque4 e ataque5 também passam na base (guardas de não regressão, aceitáveis).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Item na seção Portões de qualidade pede contrato, mock e E2E | ataque1 (item único) | corte pela seção, não vale em Governança | passou (vermelho na base) |
| Cita `R-QA` e `qa-testing` sem copiar a regra | ataque2 | trechos de 40+ caracteres da regra ausentes | passou (vermelho na base) |
| Itens antigos preservados, novo entre eles | ataque3 | item vazio do fim mantido | passou (vermelho na base) |
| Neutro, sem ferramenta de mock nem stack (`R-NEUTRO`) | ataque4, `test_forge.Neutralidade` | lista de ferramentas | passou |
| Modelo copiável sem marcador | ataque5 | sem `{{` | passou |
| Mapa só acrescenta (2 linhas) | `test_testes_tocados` | n/a | passou |

R-QA não foi alterado (fora do diff); o diff é 1 linha no modelo, 2 no mapa, o teste e o fragmento de changelog; sem guarda nova, sem mutante.

## Cenários e resultado real
- `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_constituicao_mock_contrato`: 6 testes, OK.
- `bin/forge-testes --vermelho origin/develop --modulos test_constituicao_mock_contrato`: `vermelho: base=436483d2f3c8 head=c5ada76e358c`; reverteu bin/forge-testes, changelog.d e constituicao.md; contagem: não prova (passa na base)=3; prova (asserção)=2; prova (exceção)=1.
- `python3 -m unittest tests.test_testes_tocados`: 219 testes, OK (1 pulado).
- `python3 -m unittest tests.test_forge.Neutralidade`: 3 testes, OK.
- `gh pr checks 1317` no head: tudo verde; só `bateria (espera parecer)` pendente, esperado.
