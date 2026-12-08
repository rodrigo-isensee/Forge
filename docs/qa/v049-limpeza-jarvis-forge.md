---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-limpeza-jarvis-forge
commit: 119ed2be131ec4fb6765901cc8aafe29d9a1e8d0
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049-limpeza-jarvis-forge (E1.1007, PR 1329, LIMPEZA-CLONES-VELHOS PR-9)

- ci: 119ed2be131ec4fb6765901cc8aafe29d9a1e8d0 verde

`gh pr checks 1329` no head: tudo `pass`, fora `bateria (espera parecer)` (pendente, espera este parecer). Merge com `origin/develop` limpo (`git merge-tree --write-tree`: sem conflito, inclusive no MAPA de `bin/forge-testes`).

## Achados
- A1 (bloqueante) tests/mutantes/v049-limpeza-9-2.json:2 · o campo `pedido` é `v049-limpeza-9`, o da spec 1 é `v049-limpeza`: `forge-mutante` recusa as duas juntas (rc 2, "specs de pedidos diferentes"); a rodada única exigida não roda. Igualar o `pedido`.
- A2 (bloqueante) tests/mutantes/v049-limpeza-9.json:1 · os 10 mutantes sem veredito do QA: o semáforo recusou (rc 2, load1/nproc 1,59 acima do teto 0,75). Sem veredito não aprova; refazer com a máquina abaixo do teto.
- A3 (recomendado) scripts/jarvis-forge:21 · `--cobertura` lista `limpar=0` (:21) e `--limpar) limpar=1` (:27) como "texto sem mutante"; os testes do `--limpar` os exercitam, mas sem mutante declarado.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `--limpar` roda `varrer --apagar` da vigente a partir de `~/Forge`, rc dela | `test_limpar_roda_varrer_apagar_da_vigente_no_forge_e_sai_com_o_rc_dela` | rc propagado | passa (CI) |
| fechar: limpa uma vez, rc do claude preservado | `test_fechar_a_sessao_limpa_uma_vez_e_preserva_o_rc_do_claude`, `test_dentro_do_tmux_limpa_uma_vez_por_sessao` | uma vez | passa (CI) |
| teto 300 s corta e avisa | `test_limpeza_que_passa_do_teto_e_cortada_e_avisa` | teto | passa (CI) |
| `FORGE_LIMPEZA` só 0/1; `FORGE_LIMPEZA_TETO` 1 a 300, rc 2 antes de abrir | `test_forge_limpeza_0_desliga_e_valor_estranho_recusa`, `test_teto_fora_da_faixa_recusa_antes_de_abrir` | 0, 1, 300, fora | passa (CI) |
| vigente sem varrer: aviso, nunca a ferramenta do `~/Forge` | `test_vigente_sem_varrer_avisa_e_limpar_sai_1_sem_usar_o_forge` | sem varrer | passa (CI) |
| `--limpar` + `--dev`/`--atualizar-vigente`: rc 2 | `test_limpar_nao_combina_com_dev_nem_atualizar_vigente` | combinação | passa (CI) |
| falha da limpeza avisa, não vira o rc | `test_limpeza_que_falha_avisa_e_nao_vira_o_rc_da_sessao` | falha | passa (CI) |

## Vermelho antes do verde
`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho origin/develop --modulos test_jarvis_forge_limpeza`:
```
vermelho: base=cb5bf17b8709 head=119ed2be131e módulos=test_jarvis_forge_limpeza (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-limpeza-jarvis-forge.md, scripts/jarvis-forge
contagem: não prova (passa na base)=1; prova (asserção)=10
```
O 1 que passa na base é a guarda de que a `forge-copia` do repositório tem `varrer`.

## Mutantes
Não cumprido (A1, A2). `bin/forge-mutante --cobertura --base cb5bf17b`: todas as demais linhas `coberta`; só A3 sem mutante.
