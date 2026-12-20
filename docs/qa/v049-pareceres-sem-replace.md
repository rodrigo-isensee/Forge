---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-sem-replace
commit: fdbb8c5e7d3841235c0acc6ad0721a25821ba473
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049 (PR 1597, lista fechada dos pareceres sem git replace)

- ci: fdbb8c5e7d3841235c0acc6ad0721a25821ba473 verde
Comentário: `gh pr checks 1597` no head: suíte 1 a 10 de 10, passos, pareceres, instalação, teto de pulados, mutação (lista das specs) e mutação (specs do diff, as duas) verdes; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam o parecer e o rótulo.

Primeira rodada, diff inteiro contra a `develop` (Base-sha 8a6f732d): `bin/forge_pareceres.py`, `tests/test_forge_pareceres.py`, as specs `v049-pareceres-sem-replace.json` e `v0481-f1p2-c2b.json` e o fragmento do changelog. afrouxamento real: não. A guarda ficou mais estrita: o `cat-file` que falhava e dava dormente (None) agora é Recusa; None só com o `ls-tree` de rc 0 e saída vazia; sem rede e sem o ref local segue None como antes (o RQ2 da M10.2 espera a D-2 do dono). Na spec `v0481-f1p2-c2b.json` os mutantes C2B-M4 e C2B-M8 só acompanharam o texto novo da guarda, com os mesmos testes.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| RQ1 `git replace` do commit remoto não troca a lista | `ListaFechada.test_replace_do_commit_remoto_nao_vale` | commit trocado por outro sem a lista | passou; vermelho na base |
| RQ1 `git replace` do blob não põe outro PR | `ListaFechada.test_replace_do_blob_da_lista_nao_vale` | blob trocado por `[947, 1, 2]` | passou; vermelho na base |
| None só com a lista ausente (sem rede e sem ref local) | `ListaFechada.test_sem_rede_e_sem_ref_local_dormente`, `test_sem_o_arquivo_dormente` | sem ref, sem arquivo | passou |
| RQ3 Recusa no resto: pasta, ligação simbólica, executável | `ListaFechada.test_lista_que_nao_e_arquivo_recusa` | modos 040000, 120000 e 100755 | passou; vermelho na base |
| RQ3 e RQ4 `ls-tree` ou `cat-file` que falha é Recusa com qualquer ambiente; assinatura sem opção | `ListaFechada.test_lista_que_nao_se_le_recusa_com_qualquer_ambiente` | rc 128, variáveis `FORGE_*` e `GIT_NO_REPLACE_OBJECTS=0` | passou; vermelho na base |
| Lista válida segue lida (regressão) | `ListaFechada` (19 testes) | forma, remoto sobre ref local | passou |

## Evidência
- Só afetados: `python3 -m unittest tests.test_forge_pareceres.ListaFechada` → `Ran 19 tests ... OK`.
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos tests.test_forge_pareceres` → `vermelho: base=8a6f732dfc48 head=fdbb8c5e7d38 módulos=test_forge_pareceres (restrito por --modulos)`, `contagem: não prova (passa na base)=187; prova (asserção)=4`, rc 0 (ao menos um prova e nenhum cai no head).
- Mutação: `bin/forge-mutante tests/mutantes/v049-pareceres-sem-replace.json` recusada pelo semáforo (`load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`); vale o CI do head, `mutação (specs do diff) (tests/mutantes/v049-pareceres-sem-replace.json)` e `(tests/mutantes/v0481-f1p2-c2b.json)` verdes em fdbb8c5e. Conferência da lista contra o diff: cada linha de guarda mudada tem mutante (PSR1 `--no-replace-objects`, PSR2 `tem_commit`, PSR3 regex da entrada, PSR4 `cat-file`, PSR5 e PSR6 as duas metades do `ls-tree`).
- Carga (cgroup, sem `cpu.pressure`): `cpu.stat` no início `usage_usec 60102608311`, no fim `usage_usec 60158889370 throttled_usec 13315292007`; teste afetado de 2,7 s e vermelho de 56 s.
