---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-check-pr-parecer-defeitos
commit: bed734e710650a09cb5798e2f7106db1872838e3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 check-pr-parecer-defeitos (PR 1635, lote L1 da 0.50.5)

- ci: bed734e710650a09cb5798e2f7106db1872838e3 verde

CI lido por `gh pr checks 1635` no head: suíte 1 a 10, mutação das 8 specs do diff, instalação, passos, pareceres e conferência verdes; só `bateria (espera parecer)` pendente, que espera o parecer.

## Critério → teste → resultado
Obrigações nomeadas no teste novo (`tests/test_forge_check_pr_parecer.py`): CI-ITEM-ACEITA-NENHUM-NO-PARECER, PREVIO-FALHA-POR-PARECER-OU-SUITE-FORA e FORGE-CHECK-PR-SLUG-SEM-PARECER.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Parecer de tipo não exigido com "Nenhum." reprova no `pr` como no `docs` | DocumentoUnicoNoPr.test_parecer_de_tipo_nao_exigido_com_nenhum_reprova_como_no_docs | tipo fora do exigido | passou (vermelho na base) |
| Parecer de outra branch idem | DocumentoUnicoNoPr.test_parecer_de_outra_branch_com_nenhum_reprova_como_no_docs | outra branch | passou (vermelho na base) |
| Diff pela ref e pelo `pr_da_cli` | test_com_ref_confere_o_diff_da_ref, test_pela_cli_confere_o_diff | ref distinta do HEAD | passou (vermelho na base) |
| Diff ilegível reprova (falha fechada) | test_diff_ilegivel_reprova | base inexistente | passou (vermelho na base) |
| Sem base, sem branch de trabalho, hook sem branch/status, documento fora do diff, nota sem frontmatter: nada conferido | test_sem_base_*, test_sem_branch_de_trabalho_*, test_hook_*, test_documento_fora_do_diff_*, test_sem_frontmatter_* | limites da guarda | passou (guardas negativas: passam na base, mortas pelos mutantes M17 a M20) |
| `pedido:` não conferido no registro no `pr`; conferido no estrito do `docs` | test_pr_nao_confere_o_pedido_*, test_docs_fora_do_estrito_* | registro ausente no CI | passou (vermelho na base) |
| `--previo` avisa o parecer conferido ilegível; sem `--previo` reprova | PrevioIgnoraConferidoDeOutroPr (2 testes) | previo x merge | passou |
| Sem `- ci:` cobrada, o previo não sugere a suíte do módulo | test_forge_check_pr.PrevioAceitaOCiDoRevisado (2 testes) | linha ausente / de outro sha | passou |
| Slug vira o `pedido:` dos pareceres; ambíguo, ou pedido igual ao slug, ou outra branch mantém o argumento; a ajuda diz isso | SlugViraOPedidoDosPareceres (6 testes) | 0, 1 e 2 pedidos | passou |

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho 1d6dff5bb515 --modulos test_forge_check_pr_parecer`): `vermelho: base=1d6dff5bb515 head=bed734e71065`; contagem: prova (asserção)=8, prova (API ausente)=1, não prova (passa na base)=12. Os 12 são guardas negativas (comportamento que já valia na base) e cada uma tem mutante que a mata.
- Mutação (`bin/forge-mutante` nas 3 specs do pedido, `--processos 2`): M1 a M23 todos `morreu`; M17 com `(erro)` do teste sob o mutante com o controle verde, conta como morto. Sem sobrevivente.
- Cobertura (`bin/forge-mutante --cobertura --base 1d6dff5bb515`): toda condição mudada coberta por mutante declarado; a única isenta (`bin/forge-check:497`, guarda duplicada do `cmd_docs` fundida na `conferir_documento`) tem motivo conferido contra o diff: as duas cópias viraram uma e M14 e M23 a cobrem. Aceita. As seis specs antigas editadas só ajustaram trechos `de`, e o CI as rodou verdes.
- Afetados à mão: `python3 -m unittest tests.test_forge_check_pr_parecer tests.test_forge_check_pr tests.test_conferencia_dois_pedidos`: 219 testes, OK. A suíte inteira ficou com o CI.
- Escopo fora do brief original, conferido: `bin/forge-testes` só registra o módulo novo em `FORGE_CHECK`; `tests/apoio_volta_unica.py` e a prova do corpus trazem +288 (+0,461% sobre 7150166, dentro da alçada de +0,5%; a medida em si é do review).
- Janela de carga (cgroup, sem `cpu.pressure`; `cpu.stat`): ao fim, nr_throttled 60847, throttled_usec 16423071756; a máquina tinha folga no `forge-mutante` (load1/nproc 0.00). O verde vem do CI, sem depender da janela local.
- Acessibilidade, E2E e contrato de API: n/a (CLI interna, sem tela nem API).
