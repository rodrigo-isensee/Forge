---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-escopo-spec-n
commit: 04fd55082f1f005684212afb09c3be75549e1e03
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 ENTREGA-ESCOPO-SPEC-N-E-REALINHADOS (E14.505, classe C, 1ª rodada, E14.526)

Diff de 5beee0a5 a 04fd5508: `bin/forge-check` (`escopo_declarado` e `escopo_das_voltas` recebem `raiz` e `head`; novos `realinhado_do_declarado` e `le_a_pasta_de_casos`), `tests/test_forge_check_entrega.py`, a spec `tests/mutantes/v048-entrega-escopo-spec-n.json` (M1 a M8) e o fragmento do changelog.

- ci: 04fd55082f1f005684212afb09c3be75549e1e03 vermelho (`suíte (python 3.12, parte 4/5)` cai em `test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`; a causa é o diff, A1)

## Achados
- A1 (bloqueante) bin/forge-check:10991 · o diff sobe o `interpretador` do corpus da volta de 6094490 para 6095596 (+1106) sem recalibrar `MEDIDA_DO_CORPUS`; `test_corpus_nos_dois_hooks` cai (CI parte 4/5: 6096056 contra 6094950); a base 5beee0a5 passa
- A2 (recomendado) tests/test_forge_check_entrega.py:80 · no `--vermelho`, 4 testes de `Realinhados` saem "sem veredito" (erro de assinatura na base, rc=2); mostre-os falhando por asserção na base; os M3, M4 e M6 já provam o comportamento

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Spec `<slug>-N.json` conta com `<slug>.json` declarado | `PelaConferencia.test_spec_n_do_slug_declarado_conta_como_declarada` | `-N` de slug declarado | passou (falha na base) |
| Spec `-N` de outro slug segue fora | `PelaConferencia.test_spec_n_de_outro_slug_segue_fora`; `Realinhados.test_sem_raiz_e_head_so_vale_a_spec_n` (`x-a.json`) | outro slug; sufixo não numérico | passou (o 1º passa também na base: guarda negativa, M1) |
| Fragmento apagado pela marca (branch `marca-*`, CHANGELOG declarado, ausente no head) | `Realinhados.test_fragmento_apagado_pela_marca_conta_com_o_changelog_declarado` | fragmento que segue no head; subpasta | passou (M3, M4) |
| Fora da marca ou sem CHANGELOG declarado, nada isenta | `Realinhados.test_fragmento_apagado_fora_da_marca_ou_sem_changelog_segue_fora` | branch comum; CHANGELOG não declarado | passou |
| Sem `raiz` e `head` o git não isenta | `Realinhados.test_sem_raiz_e_head_so_vale_a_spec_n` | raiz e head ausentes | passou (M2) |
| Caso `tests/hooks/<pasta>/*.json` do teste declarado que lê a pasta | `PelaConferencia.test_caso_do_teste_declarado_conta_e_o_de_outra_pasta_segue_fora`; `Realinhados.test_caso_de_teste_que_le_todas_as_pastas`; `Realinhados.test_le_a_pasta_de_casos` | outra pasta; subpasta; `*/*.json` | passou (M5, M7) |
| Teste não declarado, que não lê a pasta ou lê outra: segue fora | `Realinhados.test_caso_de_teste_que_nao_le_a_pasta_ou_nao_declarado_segue_fora` | 4 negativos | passou (M6, M8) |
| CI do head verde | `gh pr checks` | n/a | reprovado: parte 4/5 vermelha (A1) |

## Execução
- Módulos vizinhos, local (Python 3.12.3): `python3 -m unittest tests.test_forge_check_entrega tests.test_selo_e_entrega tests.test_conf_escopo` · Ran 229 tests, OK (20 min, máquina carregada).
- Vermelho: `bin/forge-testes --vermelho 5beee0a5511c59eb7b4cebea3d71989920584e8e --modulos test_forge_check_entrega` · `vermelho: base=5beee0a5511c head=04fd55082f1f módulos=test_forge_check_entrega (restrito por --modulos)`; revertidos à base: `bin/forge-check` e o fragmento. Contagem: prova (asserção)=3, prova (API ausente)=1, não prova (passa na base)=1 (a guarda negativa `test_spec_n_de_outro_slug_segue_fora`), sem veredito=4; rc=2 (A2).
- Mutantes: `bin/forge-mutante tests/mutantes/v048-entrega-escopo-spec-n.json --processos 2` · M1 a M8 `morreu` (M2 por `(erro)`, com o controle verde), rc=0.
- Cobertura: `bin/forge-mutante --cobertura --base 5beee0a5511c59eb7b4cebea3d71989920584e8e` · as 8 linhas de guarda mudadas têm mutante (M1 a M8), rc=0.
- Corpus (A1): `python3 -m unittest tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`, em cópia `git archive` de cada sha: 5beee0a5 · OK; 04fd5508 · FAIL `6095596 interpretador, acima do teto de 6094490`.
- Não rodei a suíte inteira (é do CI do PR); as partes 1, 2 e 3 do CI estavam pendentes na leitura.
