---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c4-corpo-conferido
commit: 86acad029f0e63dcc2d604c935f23a4a7cc5c407
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (E1.164, PR 1175, corte C4 do G2, D-A)

Sem especificação de UX: os critérios vêm do brief (CA-1 a CA-5 abaixo). Diff lido contra a base `4193061f`: `bin/forge_pareceres.py` (`conferido`, `vigentes` com corpo e rodada anterior, `rodada_anterior`), `bin/forge-check` (`pendencias_do_texto` como fonte única do arquivo e do status, `publicado_no_pr`, `cmd_parecer_agregar`, `parecer_anterior`, `fora_do_delta` com `anteriores`), `tests/test_forge_pareceres.py` (+162), duas specs de mutantes (11), medida do corpus e fragmento do changelog.

- ci: 86acad029f0e63dcc2d604c935f23a4a7cc5c407 verde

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

## Revalidação da volta 1 (head 939322fe, escopo incremental)
Delta desde o parecer aprovado em 8eed0ec8 (`forge-check parecer delta`): `bin/forge-check` (uma linha: `campos = (...) | {"parecer": veredito, "commit": origem}`, o status decide com o par conferido no M8.1, não com o texto), `tests/test_forge_pareceres.py` (+32, três testes de sonda em `PrPeloStatus`) e as duas specs de mutantes (C4-M12 novo; C4-M4 com `de/para` ajustado à nova linha). Nada de UX nem de contrato mudou.

| Teste novo | Obrigação | Fronteira protegida | Vermelho na base 8eed0ec8 | Resultado |
|---|---|---|---|---|
| `test_sonda_review_s1_o_parecer_que_decide_e_o_conferido` | A1 do review: os campos que chegam à `pendencias_do_texto` trazem o `parecer` do M8.1 | `parecer:aprovado` sem espaço depois de `parecer: reprovado` | falha (asserção) | passou |
| `test_sonda_seguranca_s2_parecer_sem_espaco_nao_aprova_o_failure` | A1 da segurança (C0-1): status `failure` não vira aprovado pelo corpo | mesmo corpo forjado, saída de 1 linha `o último parecer não é aprovado` | falha (asserção) | passou |
| `test_sonda_seguranca_s1_commit_sem_espaco_nao_troca_a_origem` | A1 da segurança: `commit:<e>` colado não move a origem do domínio | `commit:` sem espaço, `tests/test_tela.py` mudado no head | falha (asserção) | passou |

- Vermelho (`bin/forge-testes --vermelho 8eed0ec8 --modulos test_forge_pareceres`, carga 3,46 conferida antes): `vermelho: base=8eed0ec8a270 head=939322fed144 módulos=test_forge_pareceres (restrito por --modulos)`, `contagem: não prova (passa na base)=174; prova (asserção)=3`, saída 0; os três acima são os que provam e nenhum cai no HEAD.
- Mutantes (`bin/forge-mutante --base 8eed0ec8` com as duas specs; `base=8eed0ec8a27039284bd7fef481310f8e2e42974f mb=8eed0ec8a27039284bd7fef481310f8e2e42974f rev=939322fed1448b23e36306102cd163760b911e36`; `apoio de teste no diff: tests/test_forge_pareceres.py · todos os mutantes entram`): C4-M1 a C4-M12 todos `morreu`, com `C4-M12 · morreu · bin/forge-check:2371` e `C4-M4 · morreu · bin/forge-check:2371` (spec reajustada); C4-M6 segue morrendo por erro sob o mutante, com o teste verde sem ele. Nenhum sobrevivente.
- Linha de guarda mudada no diff (`campos = ... | {...}`): tem mutante (C4-M12 corta a união; C4-M4 troca o frontmatter por `{}`).
- Suíte inteira não rodada aqui, como manda o brief; roda no CI do PR (verde no head, ver `- ci:` acima).

- Revalidação E1.225: head 86acad02 (merge limpo da develop sobre 939322fe); forge-check parecer delta: nenhum arquivo do domínio mudou, revalida não; CI do head verde (bateria, pareceres, passos, suíte 1 a 10, instalação, teto de pulados, catraca conferência). Veredito mantido: aprovado.
