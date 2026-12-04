---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c4-corpo-conferido
commit: 3db593d4dfb73a69675c326f1a2a7ded9ddc61e7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (E1.164, PR 1175, corte C4 do G2, D-A)

Sem especificação de UX: os critérios vêm do brief (CA-1 a CA-5 abaixo). Diff lido contra a base `4193061f`: `bin/forge_pareceres.py` (`conferido`, `vigentes` com corpo e rodada anterior, `rodada_anterior`), `bin/forge-check` (`pendencias_do_texto` como fonte única do arquivo e do status, `publicado_no_pr`, `cmd_parecer_agregar`, `parecer_anterior`, `fora_do_delta` com `anteriores`), `tests/test_forge_pareceres.py` (+162), duas specs de mutantes (11), medida do corpus e fragmento do changelog.

- ci: 3db593d4dfb73a69675c326f1a2a7ded9ddc61e7 verde

`gh pr checks 1175` no head: suíte 10/10, instalação, verificações longas, `bateria (pareceres/passos/python 3.14/suíte verde, falta parecer/verificações longas)`, teto de pulados, árvore provada e `catraca (conferência)` verdes; os de push na develop `skipping`. Fora da leitura, como manda o brief: `bateria (pareceres)` à espera do parecer, `bateria` e o `catraca` (fail, espera o parecer ou o rótulo).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 paridade arquivo e status | `PrPeloStatus.test_p1_paridade_arquivo_status`, `test_p1_dominio_mais_do_comentario_vale` | mesmo texto, mesma saída nos dois caminhos | passou |
| CA-2 status sem critério reprova | `PrPeloStatus.test_p1_status_sem_criterio_reprova`, `test_p1_status_sem_linha_ci_reprova` | corpo sem critério, sem linha `- ci:` | passou |
| CA-3 bloqueante fora do delta | `PrPeloStatus.test_p1_status_bloqueante_fora_do_delta`; `Vigentes.test_p1_rodada_anterior_e_de_outro_commit`, `test_p1_anterior_que_nao_confere_fica_de_fora`, `test_p1_vigente_que_nao_vale_sem_corpo_nem_anterior` | sem rodada anterior, anterior de outro commit, anterior que não confere | passou |
| CA-4 agregado sem `- ci:` fica pending | `Agregar.test_p1_agregado_sem_linha_ci_fica_pending`, `test_aprovado_vigente_grava_success_e_imprime_as_linhas` | `ci` adiado (`{}`), linha `Parecer:` só com 4 itens | passou |
| CA-5 registro forjado recusa | `Vigentes.test_c5_registro_forjado_com_status_sem_comentario_integro_recusa`, `test_c21_status_pelo_python_nao_vale_na_leitura` | status sem comentário íntegro, sem registro do `publicar` | passou |

## Cenários e resultado real
- Módulo `tests.test_forge_pareceres` no head: `Ran 174 tests in 20.999s · OK` (a suíte inteira não rodou aqui; roda no CI do PR).
- Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_forge_pareceres`): `vermelho: base=4193061fc0c0 head=3db593d4dfb7 módulos=test_forge_pareceres (restrito por --modulos)`, `contagem: não prova (passa na base)=162; prova (asserção)=12`, saída 0, nenhum teste cai no HEAD. Os 12 que provam incluem todos os `test_p1_*` e `test_c14_aprovado_herdado_traz_a_origem`.
- Mutantes (`bin/forge-mutante` com as duas specs, carga 2,2 conferida antes, `rc=0`): C4-M1 a C4-M11 todos `morreu`; C4-M6 morreu por erro do teste declarado sob o mutante, que passa sem ele (vale como morte).
- Cobertura (`bin/forge-mutante --cobertura --base 4193061f`): toda condição Python mudada em `bin/forge-check` e `bin/forge_pareceres.py` tem mutante declarado (`coberta`); nenhuma linha de guarda sem mutante.
- Bordas lidas no diff: `sorted(..., reverse=True)` estável, equivale ao `max` anterior no empate; status que não vale devolve `(None, motivo, None)` e `publicado_no_pr` sai antes de usar o corpo; sem rodada anterior passa `[None]`, que `parecer_anterior` ignora (nada é recusado, o bloqueante fica bloqueante).
