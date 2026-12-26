---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-script-recusa
commit: 89a9c6e99a129e98d9add664c5d5c898ec8ffbd4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-26
---
# QA: v052, promoção por script recusa o clone adulterado (PR 1827, E900.511)

Aprovado. O defeito anterior não se repete no script sozinho, o alternate com acento, espaço e aspas deixou de recusar à toa e a promoção normal segue como hoje, em cópia comum e em worktree. Fica um achado baixo, no texto de uma das recusas.

- ci: 89a9c6e99a129e98d9add664c5d5c898ec8ffbd4 verde
  (check-runs do commit lidos por `gh api .../commits/<sha>/check-runs`: suíte nas dez partes, `bateria (python 3.14)`, instalação, `catraca` e os 3 jobs de mutação em success.)

## Achados

- A1 (recomendado) scripts/promover-homolog.py:244 · a recusa por substituição de objeto manda "veja git replace -l", que só lista. Seguida ao pé da letra, a recusa se repete: falta dizer que o remédio é git replace -d com o sha listado.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: o defeito anterior não se repete no script sozinho | `RefsPeloNomeInteiro.test_estado_local_nao_salva_o_parecer_desatualizado`; CT-01 | enxerto, raso, grafo, alternate, replace | passou |
| CA-2: alternate com acento, espaço e aspas não recusa à toa, e o grafo forjado nele segue recusado | `test_alternate_com_acento_e_aspas_no_caminho_nao_recusa`; CT-02 | caminho que o git escreve entre aspas | passou |
| CA-3: promoção normal como hoje, em cópia comum e em worktree | classes `Execucao`, `DryRun`, `ConferirRef`; CT-03 | cópia comum, worktree, clone com alternate, refs locais | passou |
| CA-4: cada recusa explica o que fazer | CT-04 | o remédio escrito, seguido | passou em 4 de 5; A1 |

## Cenários e resultado real

Repositórios de brinquedo, remoto local e `gh` falso; nada foi promovido de verdade. Scripts comparados: base `91917c8cd`, PR 1807 `236018f77` e head `89a9c6e99`.

### CT-01: estado local com o parecer da release desatualizado

No head, `--conferir-ref` e `--dry-run` saem com 1 nos cinco estados (enxerto, clone raso, commit-graph, commit-graph do alternate e `git replace`), cada um pela guarda própria. Sem estado local, sai com 1 pelo `forge-check pr`.

O enxerto, em 12 repositórios novos por script, só `--conferir-ref`:

| Script | Aprovou (rc 0) | Recusou |
|---|---|---|
| base | 10 | 2 |
| head | 0 | 12 |

A variação na base vem do cenário: o enxerto do brinquedo forma um ciclo na história, e o veredito sem a guarda depende da ordem em que o git percorre os commits. No head a recusa não depende disso. Nos outros estados, a base já recusava por parecer desatualizado; ali a guarda é reforço.

### CT-02: alternate (rc de `--conferir-ref` e `--dry-run`)

| Caminho | PR 1807, íntegro | head, íntegro | head, grafo forjado |
|---|---|---|---|
| com espaço, espaço no fim, `: ` no meio | 0 | 0 | 1 |
| com acento | 1 (à toa) | 0 | 1 |
| com aspas duplas | 1 (à toa) | 0 | 1 |
| acento, aspas, apóstrofo e espaço juntos | 1 (à toa) | 0 | 1 |

Os valores de "íntegro" valem com e sem commit-graph no alternate.

### CT-03: promoção normal, base contra head

Release em dia, em cópia comum, worktree e clone com alternate (`--shared`), nos modos sem opção, `--dry-run`, `--conferir-ref` e `--dry-run --ref develop --base homolog`: rc 0 nos dois, mesmas chamadas ao `gh`, mesma quantidade de linhas. A única diferença de saída é a linha do `forge-check pr`, que agora cita o sha no lugar do nome da ref.

### CT-04: o remédio de cada recusa, seguido ao pé da letra

| Recusa | O que a mensagem manda | Depois de seguir |
|---|---|---|
| commit-graph da cópia | `git commit-graph write --reachable` | a guarda passa (sobra a recusa certa, parecer desatualizado) |
| commit-graph do alternate, arquivo único e em cadeia | o mesmo, no repositório citado | rc 0 |
| pai enxertado | apagar `info/grafts` | a guarda passa |
| clone raso (também um `--depth 1` de verdade) | `git fetch --unshallow` | a guarda passa; no clone de verdade em dia, rc 0 |
| `git replace` | `git replace -l` | a mesma recusa (A1) |

Borda sem achado: num alternate sem nenhuma ref, `write --reachable` não grava nada e o grafo forjado fica. Só ocorreu no brinquedo com repositório vazio.

## Vermelho antes do verde

`bin/forge-testes --vermelho 91917c8cd01416cb86b49a5623bd14e5f0d0a895 --modulos test_promover_homolog`; `head=9a6d6de8d712` é o commit revisado mais os pareceres de review e segurança. Os 90 testes passam no head.

```
vermelho: base=91917c8cd014 head=9a6d6de8d712 módulos=test_promover_homolog (restrito por --modulos)
tests.test_promover_homolog.ContraMain.test_release_valendo_contra_a_main_passa_e_diz_o_comando · H=ok · B=falha · prova (asserção)
tests.test_promover_homolog.RefsPeloNomeInteiro.test_conferir_ref_com_ref_de_mesmo_nome_curto_le_a_remota · H=ok · B=falha · prova (asserção)
tests.test_promover_homolog.RefsPeloNomeInteiro.test_dry_run_com_ref_de_mesmo_nome_curto_le_a_remota · H=ok · B=falha · prova (asserção)
tests.test_promover_homolog.RefsPeloNomeInteiro.test_estado_local_nao_salva_o_parecer_desatualizado · H=ok · B=erro · prova (exceção)
tests.test_promover_homolog.RefsPeloNomeInteiro.test_estado_local_vale_no_worktree_e_com_git_common_dir_herdado · H=ok · B=falha · prova (asserção)
tests.test_promover_homolog.RefsPeloNomeInteiro.test_homolog_dada_vale_no_lugar_da_ref_local · H=ok · B=falha · prova (asserção)
tests.test_promover_homolog.RefsPeloNomeInteiro.test_homolog_que_nao_e_commit_ou_sem_conferir_ref_recusa · H=ok · B=falha · prova (asserção)
tests.test_promover_homolog.RefsPeloNomeInteiro.test_release_com_substituicao_recusa_nos_dois_modos · H=ok · B=falha · prova (asserção)
tests.test_promover_homolog.RefsPeloNomeInteiro.test_sem_a_origin_homolog_recusa · H=ok · B=falha · prova (asserção)
tests.test_promover_homolog.RefsPeloNomeInteiro.test_substituicao_nao_esconde_o_parecer_reprovado · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=80; prova (asserção)=9; prova (exceção)=1
```

O teste do alternate com acento passa na base, que não tem a guarda; o que ele protege contra o PR 1807 está no CT-02.

## Mutantes

`bin/forge-mutante --cobertura --base 91917c8cd01416cb86b49a5623bd14e5f0d0a895`: toda linha de guarda mudada sai `coberta`, e uma `isenta` com justificativa. A rodada é a do CI do commit revisado, lida no log dos 3 jobs: os 37 mutantes das três specs de `tests/mutantes/` morreram, nenhum sobrevivente. Dois morreram por erro do teste com o controle verde (`scripts/promover-homolog.py:246` e `:247`). Não rodei mutantes à mão.

## Não coberto

- `gh` real e promoção de ponta a ponta no GitHub.
- A suíte inteira não rodou localmente: fica com o CI.
- Acessibilidade: não se aplica, não há tela.
