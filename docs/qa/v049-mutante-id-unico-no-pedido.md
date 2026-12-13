---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-id-unico-no-pedido
commit: ea12303c335960338a538b73d445f8c7c2bb46de
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 mutante-id-unico-no-pedido (PR 1421, E1.1713)

- ci: ea12303c335960338a538b73d445f8c7c2bb46de verde

Escopo: o diff contra a develop tem só 3 arquivos (changelog.d, tests/test_mutantes_id_unico.py, tests/test_forge_mutante.py); sem código de produção. Depois de ea12303c só havia commits de parecer (headRefOid conferido).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Id repetido no pedido, fora do legado, reprova citando pedido, id e arquivos sem o conteúdo | `test_mesmo_id_em_dois_arquivos...` | duas specs, mesmo id; sem vazar `de` | passou |
| Spec dividida `<pedido>-<n>` é do mesmo pedido; pedido diferente não colide | `test_spec_dividida_e_do_mesmo_pedido...` | sufixo numérico | passou |
| Legado congelado só encolhe | `test_legado_cobre_so_o_id_congelado_e_so_encolhe` | id fora do legado, id que saiu | passou |
| Spec ilegível ou sem pedido falha fechada | `test_spec_ilegivel_ou_sem_pedido...` | JSON quebrado, pedido vazio ou número, lista, id lista | passou |
| Varredura das specs reais, com guarda de suíte vazia | `SpecsDoForge.test_specs_do_forge...` | mínimo de 1000 specs (hoje 1721) | passou |

## Cenários e resultado real
- Local: `python3 -m unittest tests.test_mutantes_id_unico` 4 testes OK; `tests.test_forge_mutante.SpecsDoForge` 1 teste OK (a pasta real passa com o LEGADO).
- Mutação à mão: duas specs novas `n-a`/`n-b` com id M1 somadas às 1721 reais: `['n: id M1 repetido em n-a.json e n-b.json']`, ou seja, a regra pega spec nova repetida sobre a pasta real.
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_mutantes_id_unico` saiu "não prova (passa na base)" nos 4 testes: o item é só teste e a base não tem código a reverter (o teste é autocontido, copia a regra do forge-mutante); a prova do vermelho é a mutação à mão acima. Aceito como limite da ferramenta, não como defeito.
- Observação: a regra `pedido_da_spec` é copiada da ferramenta (declarado no cabeçalho do teste); se a ferramenta mudar, a cópia diverge sem teste que acuse. Risco baixo, decisão do autor documentada.
- Sem teste pulado; sem banco nem navegador; sem janela de carga (não é velocidade nem E2E).
- CI do head ea12303c: `gh pr checks 1421` com bateria (passos, pareceres, verificações longas, python 3.14), suíte 1/10 a 10/10, instalação, teto de pulados, catraca, árvore já provada, tudo pass; só `bateria (espera parecer)` pendente, que espera este parecer.
- `forge-check docs --base develop`: `docs: ok`.
