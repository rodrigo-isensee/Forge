---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-testes-mapa-leitores
commit: cab1ead923ca0ecbf68ca5882f8f58a3c68a1e6c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049 testes-mapa-leitores (E1.1336, PR 1383)

- ci: cab1ead923ca0ecbf68ca5882f8f58a3c68a1e6c verde

Escopo: só os testes do item (E1.1276, `leem_o_caminho` / `pedacos_dos_literais` em `bin/forge-testes`). Sem suíte nem mutação, como manda o brief; as specs `tests/mutantes/v049-testes-mapa-leitores*.json` não foram rodadas por mim.

## Achados
- A1 (recomendado) tests/test_testes_tocados.py:430 · `test_promover_homolog_leva_aos_testes_que_o_leem...` passa também na base (vermelho: "não prova"); guarda de regressão do I-093, não prova a correção. Aceitável; o par de testes da classe prova.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Teste novo que lê agents/ ou skills/ entra no plano dirigido e no afetado sem lista à mão | LeitoresSemLista.test_teste_novo_que_le_agents_ou_skills_entra_no_plano_dirigido_e_no_afetado | literal com barra, `joinpath`, módulo que o ast não lê e cita o nome (entra) | passou; vermelho na base (asserção) |
| Quem não lê o caminho e caminho fora das duas pastas não mudam o plano | LeitoresSemLista.test_quem_nao_le_o_caminho_e_o_caminho_fora_das_duas_pastas_nao_mudam | outra pasta, nome partido ("agents/" + "qa.md"), ast ilegível sem o nome, `docs/` | passou; vermelho na base (API ausente) |
| scripts/promover-homolog.py leva aos testes que o leem (I-093) | LeitoresSemLista.test_promover_homolog_leva_aos_testes_que_o_leem_no_plano_afetado | n/a | passou; não prova na base (A1) |

## Evidência
- Local: `python3 -m unittest tests.test_testes_tocados.LeitoresSemLista` → Ran 3 tests, OK.
- Vermelho (`forge-testes --vermelho origin/develop --modulos test_testes_tocados.LeitoresSemLista`), saída 0: `vermelho: base=6fd94d030629 head=cab1ead923ca`; revertidos à base: bin/forge-testes, changelog.d/v049-testes-mapa-leitores.md; contagem: não prova (passa na base)=1; prova (API ausente)=1; prova (asserção)=1.
- CI do head: todos os checks concluídos e verdes (suíte 10/10, instalação, teto de pulados, catraca, catraca (conferência), bateria (pareceres/passos/python 3.14/verificações longas/suíte verde)); pendente só `bateria (espera parecer)`, que espera este parecer.
- Mudança em `tests/mutantes/v047-mapa-testes.json` (M8 `de`/`para`) acompanha a nova continuação de linha em `planejar`; coerente com o diff.
