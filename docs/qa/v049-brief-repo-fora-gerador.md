---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-repo-fora-gerador
commit: 3b2d64b9c1e64d7d1c9b61743503059561a95cf0
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (PR 1511, E1.2356, revalidação da volta E1.2342)

- ci: 3b2d64b9c1e64d7d1c9b61743503059561a95cf0 verde

Comentário: `gh pr checks 1511` no head 3b2d64b9 (run 49575923342): suíte 1/10 a 10/10, instalação, teto de pulados, árvore já provada, bateria (passos, verificações longas, python 3.14, pareceres, suíte verde) e as quatro specs de mutação do diff (`v049-brief-repo-fora-gerador`, `-2`, `-3`, `z075-autoconfere-brief`) concluídas com sucesso; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendem, fora da prova (PARECER-LE-O-CI).

## Escopo e diff (revalidação: só o delta da volta)
`forge-check parecer delta` (fd9ba7a1..3b2d64b9): `bin/forge-check` (Revisar-sha e Base-sha lidos no repositório do código por `refs/heads/`, cópia do parecer em branch própria no Revisar-sha, `ENVIO_LOCAL` nomeando essa branch), `tests/test_brief_repo_fora_gerador.py` (classe nova `ShaECommitNoCodigo`, 3 testes), três specs de mutante mudadas (a cópia do parecer, a cópia do autor e o Base-sha ausente da `z075-autoconfere-brief`) e uma nova (`v049-brief-repo-fora-gerador-3.json`, cinco mutantes por operando), mais o do Base-sha do código na spec 1, fragmento do changelog. Sem UI, sem API: acessibilidade e E2E não se aplicam.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do QA (E1.2334): o commit do parecer cai numa branch que o envio nomeia | `ShaECommitNoCodigo.test_commit_do_parecer_cai_na_branch_que_o_envio_nomeia` (executa o `worktree add` do brief, commita, exige 1 branch contendo o sha e igual à citada no envio) | branch revisada já presa em outra worktree | passou, vermelho na base |
| Revisar-sha e Base-sha saem do repositório do código, não do de controle | `test_revisar_sha_e_base_sha_saem_do_repositorio_do_codigo` | mesma branch com sha diferente nos dois repositórios | passou, vermelho na base |
| Tag homônima não sombreia a branch (Revisar-sha e base do autor) | `test_tag_homonima_nao_sombreia_a_branch` | tag `melhoria/x` e tag `develop` em commit fora da base | passou, vermelho na base |
| Forma local do parecer e do autor (`refs/heads/<base>`, branch própria) | `test_parecer_sem_push_nem_clone`, `test_codigo_sem_push_nem_clone_e_com_a_forma_local` (ajustados) | forma do comando | passaram, vermelhos na base |
| Sem a opção a saída não muda | `test_sem_a_opcao_a_saida_traz_clone_e_push` (ganhou `Base-sha: PREENCHER`) | regressão | passou (passa na base, controle) |

## Vermelho antes do verde
`bin/forge-testes --vermelho fd9ba7a11a1e05be4f207981a1719fc6f1fc97df --modulos test_brief_repo_fora_gerador` (rc 0), rodado por mim:

```
vermelho: base=fd9ba7a11a1e head=3b2d64b9c1e6 módulos=test_brief_repo_fora_gerador (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-brief-repo-fora-gerador.md, docs/qa/v049-brief-repo-fora-gerador.md, docs/reviews/v049-brief-repo-fora-gerador.md, docs/security/v049-brief-repo-fora-gerador.md
mantidos no HEAD: tests/mutantes/v049-brief-repo-fora-gerador-2.json, tests/mutantes/v049-brief-repo-fora-gerador-3.json, tests/mutantes/v049-brief-repo-fora-gerador.json, tests/mutantes/z075-autoconfere-brief.json, tests/test_brief_repo_fora_gerador.py
tests.test_brief_repo_fora_gerador.ComOCodigoFora.test_codigo_sem_push_nem_clone_e_com_a_forma_local · H=ok · B=falha · prova (asserção)
tests.test_brief_repo_fora_gerador.ComOCodigoFora.test_parecer_sem_push_nem_clone · H=ok · B=falha · prova (asserção)
tests.test_brief_repo_fora_gerador.ShaECommitNoCodigo.test_commit_do_parecer_cai_na_branch_que_o_envio_nomeia · H=ok · B=falha · prova (asserção)
tests.test_brief_repo_fora_gerador.ShaECommitNoCodigo.test_revisar_sha_e_base_sha_saem_do_repositorio_do_codigo · H=ok · B=falha · prova (asserção)
tests.test_brief_repo_fora_gerador.ShaECommitNoCodigo.test_tag_homonima_nao_sombreia_a_branch · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=11; prova (asserção)=5
```

Os três testes das sondas (A1 do review e do QA, A1 e A2 da segurança) caem na base e passam no head. Os 11 que passam na base são os de recusa e controles de regressão, já provados na 1.ª rodada.

## Mutantes
`bin/forge-mutante --cobertura --base fd9ba7a11a1e05be4f207981a1719fc6f1fc97df`: as linhas de guarda mudadas (11835, 11836, 11843, 11844, 11899) vêm `coberta` (cada uma com o mutante declarado, "declarado, não provado" localmente), sem condição sem mutante; o operando `etapa in ETAPAS_DE_PARECER` e o `parecer`/`None` da cópia têm mutante na spec 3 e nas specs 1 e 2.

`bin/forge-mutante --base fd9ba7a11a1e05be4f207981a1719fc6f1fc97df` com as quatro specs: recusou por carga nas cinco tentativas espaçadas (semáforo 3, load1/nproc 1.00 no teto 0.75), sem contornar a trava; nada foi executado, então não é veredito local. A prova é o job do CI no mesmo head, como o brief manda: `mutação (specs do diff)` das quatro specs e `mutação (lista das specs)` concluídos com sucesso no run 49575923342. Nenhum sobrevivente declarado no CI.

## Sondas
- S1 · rodar o `worktree add` que o brief de parecer traz e commitar nela · espera: o commit pertence a uma branch única, a que o envio nomeia · obtido: `test_commit_do_parecer_cai_na_branch_que_o_envio_nomeia` passa no head e cai na base

## Parecer
Aprovado. O defeito A1 da 1.ª rodada (commit do parecer em HEAD solto) está corrigido e protegido por teste que executa o comando do brief; os dois furos da segurança (shas do repositório errado, tag homônima) também. Nenhum achado novo no delta. O A2 recomendado da 1.ª rodada segue como cartão depois do merge (fora deste delta).

Janela de carga (`cpu.stat` do cgroup, sem `cpu.pressure`): início da rodada `nr_throttled` 365086, `throttled_usec` 38233299100; fim `nr_throttled` 367016, `throttled_usec` 38272032730. Não é rodada de velocidade nem E2E; a carga alta só atrasou o mutante local.
