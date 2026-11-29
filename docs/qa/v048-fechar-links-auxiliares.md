---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-links-auxiliares
commit: f97b65ec04bbd22f771c77829f168ef51ba04438
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-fechar-links-auxiliares (E14.336)

- ci: f97b65ec04bbd22f771c77829f168ef51ba04438 verde via 955b397076f729f80f4411fd19a4838aa3064fba

Diff conferido (`1bc33680...f97b65ec`): `bin/forge-fechar` (+6/-3), 3 testes em `tests/test_forge_fechar.py`, spec `v048-fechar-links-auxiliares.json` (4 mutantes), M3 de `z075-fechar-promovivel.json` realinhado. Os runs do `f97b65ec` e do `eb183ea6` foram cancelados pelo envio dos pareceres seguintes; o descendente `955b3970` (diff de `f97b65ec` só em `docs/reviews/` e `docs/security/`, G3.7) fechou verde: suíte 1 a 5/5, bateria (pareceres, passos, python 3.14, verificações longas), instalação, árvore já provada; `catraca` verde.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| FECHAR-LINKS-DOS-AUXILIARES: promover-homolog vem da árvore real do script chamado por link | `AuxiliaresPeloLink.test_promover_sai_da_arvore_real` | link com `promover-homolog.py` falso ao lado | passou (cai na base) |
| idem: catraca.py da árvore real | `AuxiliaresPeloLink.test_catraca_sai_da_arvore_real` | link com `catraca.py` falsa ao lado | passou (cai na base) |
| idem: forge-copia do `--limpar` da árvore real | `LimparPeloLink.test_forge_copia_sai_da_arvore_real` | link com `forge-copia` falso; clone apagado pelo real | passou (cai na base) |

## Cenários e resultado real
- Vermelho: `bin/forge-testes --vermelho 1bc336800b4f --modulos tests.test_forge_fechar`: `vermelho: base=1bc336800b4f head=f97b65ec04bb módulos=test_forge_fechar`; os 3 testes novos `H=ok · B=falha · prova (asserção)`; contagem: não prova (passa na base)=42; prova (asserção)=3.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-fechar-links-auxiliares.json`: M1, M2, M3, M4 `morreu` (linhas 368, 369, 371, 960). Um mutante por linha de guarda mudada (as 4 linhas do diff).
- `bin/forge-mutante tests/mutantes/z075-fechar-promovivel.json`: 14 mutantes, todos `morreu` (M3 realinhado incluso).
- `--cobertura --base 1bc33680`: `não coberto: bin/forge-fechar` (shell, fora da checagem Python; a cobertura é a lista conferida à mão acima).
- `$eu` (linhas 246-251) segue os links até o arquivo real, então `${eu%/*}/..` é a árvore real.
