---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-sai-do-rascunho
commit: 236018f7746e8be7140027854922fc24bd15afa4
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-26
---
# QA: v052, promoção sai do rascunho (PR 1807, E900.497, volta E900.474)

Aprovado. O bloqueante anterior está fechado: a release desatualizada que passava com um estado local da cópia agora recusa no hook, no `--conferir-ref` e no `--dry-run`. Fica um achado baixo, que recusa a mais e não deixa passar nada.

- ci: 236018f7746e8be7140027854922fc24bd15afa4 verde
  (check-runs do commit lidos por `gh api .../commits/<sha>/check-runs`: `bateria (python 3.14)`, as 10 partes da suíte, o teto de pulados e os 7 jobs de mutação em success. A `catraca` teve uma execução vermelha e a seguinte verde.)

## Achados

- A1 (recomendado) scripts/promover-homolog.py:244 · alternate com caminho fora do ASCII: `count-objects -v` devolve o caminho entre aspas, e a release é recusada com "o commit-graph não confere", mesmo sem commit-graph. Recusa a mais, com motivo errado; o pai forjado segue recusado.

## Achados do parecer anterior (E900.462)

| Achado | Estado | Sonda que prova |
|---|---|---|
| A1 (bloqueante): release desatualizada passa com estado local | fechado | pai enxertado: `gh pr ready` rc 0 em `880ff410a` e rc 2 no head; `--conferir-ref` e `--dry-run` rc 0 e rc 1 |

## Estado local, antes e depois

Repositório de brinquedo, remoto local, `gh` falso, código mudado depois do parecer da release. Scripts e hook de `880ff410a` contra os do head, com o mesmo estado.

| Estado local | hook `gh pr ready` (antes / head) | `--conferir-ref` e `--dry-run` (antes / head) |
|---|---|---|
| nenhum | 2 / 2 | 1 / 1 |
| pai enxertado | **0** / 2 | **0** / 1 |
| clone raso | 2 / 2 | 1 / 1 |
| commit-graph forjado | 2 / 2 | 1 / 1 |
| commit-graph forjado no alternate | 2 / 2 | 1 / 1 |

Só o pai enxertado enganava o veredito neste cenário. Nos outros três, o código de antes já recusava por parecer desatualizado; a guarda nova é reforço, e os testes dela conferem o motivo da recusa.

Bordas além dos testes do autor:

| Borda | Resultado |
|---|---|
| commit-graph em cadeia de 2 camadas, pai forjado na camada de baixo | recusa, "não confere com os objetos" |
| alternate com acento no caminho, com pai forjado | recusa |
| alternate com acento no caminho, sem commit-graph | recusa a mais (A1) |
| cópia principal do Forge: não rasa, sem pai enxertado, sem alternate, `commit-graph verify` rc 0 | a guarda nova não a recusa |

## Critério → teste → resultado (só o delta)

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Release só se confere com a leitura local íntegra | `RefsPeloNomeInteiro.test_estado_local_nao_salva_o_parecer_desatualizado`; `Recusadas`, o mesmo nome | enxerto, raso, grafo, alternate | passou |
| Vale em worktree e com `GIT_COMMON_DIR` herdado | `test_estado_local_vale_no_worktree_e_com_git_common_dir_herdado` | variável herdada | passou |
| Clone íntegro não é recusado | `test_commit_graph_integro_nao_recusa` | commit-graph presente | passou |
| O `fetch` segue com a configuração do ambiente | `test_fetch_segue_com_a_configuracao_do_ambiente` | apelido de URL por `GIT_CONFIG_*` | passou |
| Sem aviso de descontinuado no stderr | `test_git_do_script_sem_o_aviso_de_descontinuado_no_stderr` | stderr vazio | passou |

`hooks/parecer.py` muda só um espaço no `import`; `docs/hooks.md` e o fragmento do changelog descrevem a recusa nova.

## Afrouxamento real

**Sim**, o mesmo já declarado: o agente passa a poder rodar `gh pr ready promocao/<versão>` com a conferência aprovada. A volta E900.474 só aperta.

## Vermelho antes do verde

`bin/forge-testes --vermelho 880ff410a --modulos <módulo>`, um módulo por rodada; `head=52e61f238689` é o commit revisado mais o parecer de segurança. Nenhum teste dos dois módulos cai no head.

```
vermelho: base=880ff410a6c6 head=52e61f238689 módulos=test_hook_promocao_sai_do_rascunho (restrito por --modulos)
tests.test_hook_promocao_sai_do_rascunho.Recusadas.test_estado_local_nao_salva_o_parecer_desatualizado · H=ok · B=erro · prova (exceção)
contagem: não prova (passa na base)=30; prova (exceção)=1
vermelho: base=880ff410a6c6 head=52e61f238689 módulos=test_promover_homolog (restrito por --modulos)
tests.test_promover_homolog.RefsPeloNomeInteiro.test_estado_local_nao_salva_o_parecer_desatualizado · H=ok · B=erro · prova (exceção)
tests.test_promover_homolog.RefsPeloNomeInteiro.test_estado_local_vale_no_worktree_e_com_git_common_dir_herdado · H=ok · B=falha · prova (asserção)
tests.test_promover_homolog.RefsPeloNomeInteiro.test_git_do_script_sem_o_aviso_de_descontinuado_no_stderr · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=86; prova (asserção)=2; prova (exceção)=1
```

Janela de carga (`cpu.stat` do cgroup), do começo ao fim do vermelho: `usage_usec` 37916465884 a 40214286765, `throttled_usec` 14338097139 a 15353088661.

## Mutantes

`bin/forge-mutante --cobertura --base ad6989405766d23df8bb84082ddd7a8b0ce92607`: toda linha de guarda mudada sai `coberta`. A rodada é a do CI do commit revisado (`mutação (specs do diff)` em success nas 7 specs); não rodei mutantes à mão.
