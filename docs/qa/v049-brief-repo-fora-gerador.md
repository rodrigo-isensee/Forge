---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-repo-fora-gerador
commit: fd9ba7a11a1e05be4f207981a1719fc6f1fc97df
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (PR 1511, E1.2334)

- ci: fd9ba7a11a1e05be4f207981a1719fc6f1fc97df verde

Comentário: `gh run view 49551938507` (run do CI no fd9ba7a1): suíte 1/10 a 10/10, instalação, teto de pulados, árvore já provada, bateria (passos, verificações longas, python 3.14, pareceres) e as três pernas de mutação (lista das specs e as duas specs do diff) concluídas com sucesso; os `skipping` são de push na develop. O head e79f350f só soma `docs/reviews/`; o `bateria (pareceres)` dele vermelho espera os pareceres e fica fora da prova (PARECER-LE-O-CI).

## Achados

- A1 (bloqueante) bin/forge-check:11768 · Brief de parecer com `--codigo-em`: a cópia sai com `worktree add --detach` e o envio manda commitar o parecer nela; o commit fica em HEAD solto (provado: não é ancestral de `melhoria/x`), e o dono não o envia. Falta dizer onde o commit cai.
- A2 (recomendado) bin/forge-check:11908 · Com `--codigo-em`, o brief de parecer ainda traz a linha G3 (`gh pr checks`) e o PQ `forge-check pr --previo`, que leem um PR que a forma local não abre; decidir o que vale sem PR (cartão, fora deste item).

## Escopo e diff (1.ª rodada: tudo)
Diff `265e408f..fd9ba7a1`: `bin/forge-check` (+47/-8: `repositorio_do_codigo`, `linha_da_copia_local`, `ENVIO_LOCAL`, ramo em `montar_brief` e `cmd_brief_gerar`, opção `--codigo-em`), `bin/forge-testes` (módulo novo no mapa), `tests/test_brief_repo_fora_gerador.py` (13 testes), duas specs de mutante, fragmento do changelog. Sem UI, sem API, sem gatilho de segurança (`R-SEGURANCA`): acessibilidade e E2E não se aplicam.

## Critério → teste → resultado
Sem especificação UX: os critérios são os do cartão E1.2326 (brief sem push, sem clone, com worktree no código; sem a opção, nada muda; recusas).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Brief de código sem `git push`, sem `forge-copia clone`, sem PQ `ls-remote`, com `worktree add --no-track -b` | `test_codigo_sem_push_nem_clone_e_com_a_forma_local` | n/a | passou |
| Brief de parecer sem push e sem clone, com `worktree add --detach` | `test_parecer_sem_push_nem_clone` | n/a | passou, mas o texto testado é o do defeito A1 (o teste confere a forma, não o destino do commit) |
| Sem branch, sai sem cópia | `test_sem_branch_sai_sem_copia` | branch vazia | passou |
| Cópia fora da forma de shell não vai ao comando | `test_copia_fora_da_forma_de_shell_nao_sai` | controle com espaço | passou |
| Sem a opção a saída não muda | `test_sem_a_opcao_a_saida_traz_clone_e_push` | regressão | passou (passa na base, como controle) |
| Recusas: não repositório, cwd, subpasta, controle, worktree do controle, relativo, forma de shell, inexistente | 8 testes de `Recusa` | topo, `.git` comum igual, caminho relativo, espaço, inexistente | passaram |
| Commit do parecer chega a uma branch que o dono envia | nenhum | HEAD solto | sem teste: falha provada por sonda (A1) |

## Vermelho antes do verde
`bin/forge-testes --vermelho 265e408f7be0b44a0e9feda7ab056180e4846a09 --modulos test_brief_repo_fora_gerador` (rc 0):

```
vermelho: base=265e408f7be0 head=e79f350f8ac4 módulos=test_brief_repo_fora_gerador (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, changelog.d/v049-brief-repo-fora-gerador.md, docs/reviews/v049-brief-repo-fora-gerador.md
mantidos no HEAD: tests/mutantes/v049-brief-repo-fora-gerador-2.json, tests/mutantes/v049-brief-repo-fora-gerador.json, tests/test_brief_repo_fora_gerador.py
contagem: não prova (passa na base)=1; prova (asserção)=12
```

O único que passa na base é o controle de regressão (`test_sem_a_opcao_a_saida_traz_clone_e_push`), esperado.

## Mutantes
`bin/forge-mutante --cobertura --base 265e408f7be0b44a0e9feda7ab056180e4846a09`: as 11 linhas de guarda mudadas em `bin/forge-check` (11754, 11755, 11758, 11762, 11769, 11864, 11865, 11889, 11903, 11990, 11992) vêm `coberta`, sem condição sem mutante. A 1.ª tentativa de `bin/forge-mutante` recusou por carga (semáforo 3, load1/nproc 1.00); na 3.ª, com folga (load1/nproc 0.00), rodei as duas specs juntas:

```
forge-mutante: pedido=v049 rev=e79f350f8ac4 duas specs (as 15 linhas de saída, uma por mutante)
morreu · bin/forge-check:11754
morreu · bin/forge-check:11755
morreu · bin/forge-check:11758
morreu · bin/forge-check:11762
morreu · bin/forge-check:11769
morreu · bin/forge-check:11864
morreu · bin/forge-check:11889
morreu · bin/forge-check:11903
morreu · bin/forge-check:11990
morreu · bin/forge-check:11992
morreu · bin/forge-check:11755
morreu · bin/forge-check:11758
morreu · bin/forge-check:11864
morreu · bin/forge-check:11864
morreu · bin/forge-check:11865
```

Nenhum sobrevivente. O código testado (fd9ba7a1) e o rodado (e79f350f) diferem só em `docs/reviews/`. Limite: o mutante da linha 11889 mata no texto de `ENVIO_LOCAL` e não no destino do commit, por isso a falha de A1 passa pela suíte e pelos mutantes.

## Sondas (cenários além do teste)
- S1 · `--codigo-em` com o caminho do topo, com barra final, com `/../` e com uma worktree do repositório do código (nenhuma é a do controle): as quatro geram o brief com o `git -C <caminho real> worktree add`; o caminho com `..` sai normalizado.
- S2 · A1 reproduzido fora do código do autor: no repo `codigo`, `melhoria/x`; `git worktree add --detach par melhoria/x`; commit do parecer nela: `git branch --contains HEAD` lista só `(HEAD detached at ...)` (0 branches reais) e `git merge-base --is-ancestor HEAD melhoria/x` sai com `nao-ancestral`. O dono não acha o commit pela branch e o `forge-check pr` da branch não o vê.
- S3 · `--gravar` com `--codigo-em` grava o brief normalmente (`docs/briefs/exemplo-revisor-exemplo-1.md`).

## Parecer
Reprovado por A1: o requisito do item é que a entrega seja o commit local que o dono do repositório do código envia, e na forma do parecer esse commit não pertence a nenhuma branch. Defeito provado (S2), severidade alta (contorno: o dono traz o sha à mão, o que o brief não diz). Bug aberto sem relatório separado em `docs/qa/bugs/`, por o brief pedir só o arquivo do parecer. Correção é do autor (`forge:software-engineer`): dizer no brief o destino do commit do parecer (branch própria do revisor, ou o revisor informa o sha) e ter teste que confira o destino; o mutante por operando acompanha a linha mudada. A2 vira cartão depois do merge.

Janela de carga: não é rodada de velocidade nem E2E; a rodada dos mutantes teve carga na 1.ª tentativa (`cpu.stat` do cgroup, sem `cpu.pressure`: `nr_throttled` 340895 e `throttled_usec` 36782955641 antes; 341022 e 36785913742 antes da 3.ª tentativa) e folga na 3.ª.
