---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c4
commit: 4d45642f179ea23bb6696a80527ecec5828bf9ca
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049-mescla-automatica-c4 (E1.2940, PR 1599, 4º corte RB6, primeira rodada)

afrouxamento real: não. O RB6 só estreita o `--disparo`; o teste removido (`test_parecer_da_branch_noutro_nome_vale_como_no_forge_check_pr`) é aperto e não perda: o caso dele (parecer de outro nome depois do `commit:`) é o que o cartão manda parar (`docs/kanban/mescla-automatica-2935.md`: "num parecer de outro nome"), e `test_parecer_de_outro_nome_para` cobre o mesmo cenário com o resultado invertido (rc=1, frase RB6). Nenhum arquivo de portão muda e nenhuma regra com ID é afrouxada. Efeito prático: parecer de volta com nome diferente do pedido ou da branch vai ao merge manual (falha fechada).

## Achados
- A1 (bloqueante) tests/mutantes/v049-mescla-automatica-c3-2.json:1 · `ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` falha: `de` sem âncora única em c3-2 M15-M17 (laço `for pasta in reviews qa security` agora duplicado) e em v049-merge-esperar-pareceres E2 (texto virou `$nome_de`). Alinhar no mesmo commit. Bug em docs/qa/bugs/.
- A2 (bloqueante) tests/test_fechar_automatico.py:473 · `test_reval_delta.Guarda.test_caminho_de_texto_so_e_citado_como_a_lista_conhece` falha: a citação `"README.md"` no teste é caminho de texto novo fora da lista. Tirar a citação ou levá-la à lista.
- A3 (recomendado) bin/forge-fechar:2716 · o `die "não tenho o commit: do parecer"` de `parecer_herda_so_parecer` não tem mutante nem teste que o alcance (o 3c já exige os 40 hex); declarar equivalente ou testar.

## Critério → teste → resultado
Critérios do cartão (`docs/kanban/mescla-automatica-2935.md`: RB6, AT8, CA10); corte de CLI, sem especificação de UX.
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só commit de parecer do pedido entre `commit:` e head segue (nome do pedido e da branch, A e M) | `test_commit_so_de_parecer_do_pedido_depois_do_parecer_segue` | nome exato, A/M | passa |
| CA10/AT8: `docs/security/aceites/` depois do parecer para | `test_commit_em_aceites_depois_do_parecer_para` | arquivo de aceite | passa (não prova na base: o RB4 já parava) |
| Outro arquivo, outro nome, subpasta, misto no mesmo commit, apagado e modo 100755 param | `test_commit_em_outro_arquivo_depois_do_parecer_para`, `test_commit_em_um_parecer_e_noutro_arquivo_no_mesmo_commit_para`, `test_parecer_apagado_depois_do_parecer_para`, `test_modo_do_arquivo_do_parecer_diferente_de_100644_para`, `test_parecer_de_outro_nome_para` | lista exata, A/M, 100644 | passam; provam na base |
| Todos os commits do intervalo contam, não só o último | `test_commit_fora_de_parecer_no_meio_de_commits_de_parecer_para` | meio do intervalo | passa; prova |
| Cada parecer (review, QA, segurança) tem o seu `commit:` | `test_cada_parecer_tem_o_seu_commit_e_o_de_qa_e_o_de_seguranca_tambem_contam` | 3 pastas | passa; prova |
| `commit:` ausente, malformado, repetido, inexistente, não-commit, não ancestral | `test_commit_ausente_malformado_ou_repetido_para`, `test_commit_inexistente_ou_que_nao_e_commit_para`, `test_commit_que_nao_e_ancestral_do_head_para` | vazio, 39/41 hex, maiúscula, duplicado | passam; provam |
| Merge no meio para | `test_commit_de_merge_no_meio_para` | 2 pais | passa; prova |
| Leitura que falha para (falha fechada) | `test_leitura_dos_commits_que_falha_para_sem_merge` | `rev-list` e `diff-tree` | passa; prova |
| Sem a opção nada muda | `test_sem_o_disparo_o_commit_fora_de_parecer_segue_o_caminho_manual` | caminho manual | passa |
| Regra única para os dois caminhos (`avancar_so_de_parecer`) | testes existentes do `--esperar-pareceres` | refatoração | passam (77 testes, rc=0); as specs de mutantes antigas quebraram (A1) |

## Cenários e resultado real
- PQ-2: `python3 -I tests/test_fechar_automatico.py` no 4d45642f: `Ran 77 tests in 204.343s`, `OK`, rc=0.
- Vermelho antes do verde (`bin/forge-testes --vermelho 685b1958793d1f33f687e4a412d33f552bc84275 --modulos test_fechar_automatico`, rc=0): `vermelho: base=685b1958793d head=4d45642f179e módulos=test_fechar_automatico`; `contagem: não prova (passa na base)=65; prova (asserção)=12`. Os 12 que provam são os de falha do RB6; os que passam na base são caminho feliz, o do RB4 e os herdados.
- Mutantes: 15 em `tests/mutantes/v049-mescla-automatica-c4.json`; o CI do mesmo sha traz `mutação (specs do diff) (tests/mutantes/v049-mescla-automatica-c4.json)` pass em 2m15s (não rerodei: a suíte inteira por mutante leva uns 200 s). `bin/forge-mutante --cobertura --base dd93e13f1457f6d8df2130c3a25dc02c361a9b7c`: M1 a M8 cobrem as linhas de guarda mudadas; só `so_commits_de_parecer() {`, `}` e `commits_pareceres=""` ficam "texto sem mutante" (sem condição).
- shellcheck: `shellcheck -S info bin/forge-fechar` limpo. `git diff --name-only origin/develop...HEAD` lista só `bin/forge-fechar`, `changelog.d/v049-mescla-automatica-c4.md`, `tests/mutantes/v049-mescla-automatica-c4.json` e `tests/test_fechar_automatico.py`.
- Suíte inteira no CI do head (run 50498465936), `gh pr checks 1599`: partes 1, 3 e 4 verdes; partes 7/10 e 9/10 falham (A2 e A1, reproduzidas localmente, comandos no bug); as demais pendentes na leitura; `bateria` e `bateria (pareceres)` falham por esperar parecer.
- Bug: `docs/qa/bugs/v049-mescla-automatica-c4-specs-e-lista-quebradas.md`.
- Janela de carga: não aplicável (não é teste de velocidade nem E2E).
- ci: 4d45642f179ea23bb6696a80527ecec5828bf9ca vermelho (suíte partes 7/10 e 9/10)
- suíte: python3 -I tests/test_fechar_automatico.py rc=0 módulos=test_fechar_automatico
