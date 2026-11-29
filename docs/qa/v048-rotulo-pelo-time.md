---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-pelo-time
commit: e2d90cc688db5e78cd39ce9a49ff7899fda1c73a
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 rótulo afrouxa-regra pelo time na develop e na homolog (E14.273, PR 1000, 1ª rodada, head e2d90cc6)

Diff desde a base 03eeb589: `docs/regras/R-LIMITES.md`, `skills/briefs-e-conferencia/conferencia-da-entrega.md`, `tests/config.json`, `tests/test_jarvis_rotulo_pelo_dono.py`, `changelog.d/`. Sem código de `bin/`, `hooks/` ou `.githooks/`: não há mutante a declarar. Reprovado por um defeito de CI: o teste de métricas do texto reprova `R-LIMITES.md` no head.

- ci: não verde no `e2d90cc688db5e78cd39ce9a49ff7899fda1c73a`: `suíte (python 3.12, parte 4/5)` falhou (run 46246138322); os demais checks do head, fora `bateria (pareceres)`, `bateria` e `catraca`, passaram ou seguiam em curso. Sem a linha `ci: ... verde`.

## Critério → teste → resultado
| Obrigação (decisão do dono de 29/11, opção A) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Na `main` o rótulo segue só do dono e o PR da `main` lista toda regra afrouxada | `RotuloNaMainSoDoDono.test_main_segue_do_dono_e_lista_as_regras` | a exceção do time vem depois da proibição (`index`) | passa; falha na base |
| O texto antigo sem base saiu | `RotuloNaMainSoDoDono.test_texto_antigo_sem_base_saiu` | frase antiga ausente | passa; falha na base |
| Na `develop`/`homolog` o time renova só com as três revisões aprovadas no head | `RotuloNaDevelopEHomologPeloTime.test_regra_exige_as_tres_revisoes_no_head_e_aponta_a_conferencia` | remissão a `conferencia-da-entrega.md` | passa; falha na base |
| `forge-check pr` aprovado no head e registrado no Histórico antes de aplicar | `RotuloNaDevelopEHomologPeloTime.test_skill_exige_forge_check_pr_no_head_registrado_antes` | "sem isso, não renova" | passa; falha na base |
| Na `main` continua decisão do dono que cite o head (P9) | `RotuloNaDevelopEHomologPeloTime.test_skill_renova_pelo_time_fora_da_main` | ramo da `main` preservado | passa; falha na base |
| Invariantes protegem a `main` (trecho da main e 4 novos) | `tests/config.json` `invariantes` (testes estruturais do CI) | trecho removido derruba a suíte | invariantes conferidas no diff; a suíte do CI tem a parte 4/5 vermelha por outro teste (A1) |
| Texto de `R-LIMITES.md` dentro do teto de métrica | `test_metricas_texto.MetricasDoTexto.test_nenhuma_metrica_passa_do_teto` | `frase_max` 47 | **falha** (A1) |

## Execução
- Vermelho antes do verde: `bin/forge-testes --vermelho 03eeb589a --modulos test_jarvis_rotulo_pelo_dono` · `vermelho: base=03eeb589aafc head=e2d90cc688db`; 5 testes novos "prova (asserção)" e 3 herdados "não prova (passa na base)" (os da renovação anterior, que seguem válidos); contagem: não prova=3; prova=5.
- `python3 -m unittest tests.test_jarvis_rotulo_pelo_dono` · 8 testes, OK.
- `python3 -m unittest tests.test_forge tests.test_orcamento_instrucao` · 663 testes, OK.
- `python3 -m unittest tests.test_metricas_texto` · FAIL: `docs/regras/R-LIMITES.md: frase_max = 58 passa do teto 47 em 11`, a linha do item do rótulo (reproduzido local e igual ao CI).
- O texto das regras e da skill confere com a decisão: a `main` fica do dono, a exceção é só `develop` e `homolog`, com a condição do `forge-check pr` no head.

## Achados
- A1 (bloqueante) docs/regras/R-LIMITES.md:11 · o item novo do rótulo tem uma frase de 58 palavras, teto 47 (`test_metricas_texto`, vermelho no CI, parte 4/5, e local). Parta a frase em duas sem mudar o sentido, mantendo os trechos das invariantes; não suba o teto.
