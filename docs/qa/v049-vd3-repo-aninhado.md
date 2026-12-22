---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-repo-aninhado
commit: 3fb28763dabccb51c3c647aef88213263292a150
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-22
---
# QA: v049 VD-3 no repositório git dentro do projeto (PR 1668, E1.3420 e E1.3423)

- ci: 3fb28763dabccb51c3c647aef88213263292a150 verde
`gh pr checks 1668` no head 3fb28763: suíte 3.12 partes 1 a 10, teto de pulados, instalação 3.14, mutação das três specs do diff, passos, pareceres, verificações longas e conferência da catraca: pass; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes.

afrouxamento real: sim, por um caminho (A2). Nos arranjos de pasta sondados, o head não perde bloqueio; com erro de leitura num `.forge` acima do projeto, perde o que a 0.50.4 e a develop dão.

## Achados
- A1 (recomendado) bin/forge-check:13621 · (negocio) só o 1.º marcador entra: repo sem marcador dentro do clone ou worktree em .forge/wt, ou sob subpasta marcada sem cache, segue calado com o projeto atrasado; igual na 0.50.4 e na develop.
- A2 (bloqueante) bin/forge-check:13621 · critério mudou: defeito provado do diff e há caminho sem ataque. A lista não para no 1.º marcador: até o Python 3.12, erro ao ler .forge acima do projeto vira aviso (0.50.4 e develop bloqueiam). Usar next() sobre gerador.

## Notas sobre os achados
Correção desta rodada: publiquei antes o A2 como recomendado, por raridade. A raridade mede a severidade, não se há defeito: é perda de bloqueio trazida pelo diff, e o item é não afrouxar. O parecer de segurança (E1.3422) aponta o mesmo ponto, com o caminho sem ataque de um `.forge` de outro usuário acima do projeto. Na volta: reproduzir com um `is_file` que levanta erro acima do marcador, na raiz e no repo de dentro, e um mutante que volte à lista com `[:1]`. O A1 é limite anterior ao PR; os dois primeiros arranjos dele estão declarados no corpo do PR, o da subpasta marcada não. Teste de negócio do A1: dúvida (mudaria quando o comando bloqueia), vai ao dono.

## Critério → teste → resultado
Sem especificação de UX (correção de controle). Obrigações do brief (E1.3423).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S1 (repo de dentro) e S2 (marcador acima) bloqueiam pela linha de comando | sonda da CLI: `pr`, `entrega`, `brief gerar`, `brief selar`, `brief mensagem` | subcomandos que bloqueiam | passou: head e 0.50.4 bloqueiam, develop segue; `docs` só avisa |
| Nenhum arranjo perde bloqueio | sonda diferencial das três versões (grade abaixo) | pasta de onde se roda | passou |
| Nenhum arranjo legítimo passa a bloquear à toa | sonda: repo externo, projeto em dia, sem cache, uma correção atrás, Forge fora de projeto | falso positivo | passou |
| Testes novos falham contra a develop | `forge-testes --vermelho` | código da base | passou: 6 de 7 provam; o 7.º confere falso positivo |
| Mutantes das três specs | jobs de mutação do CI | linhas de guarda do diff | passou: 20 mortos (5, 8 e 7), nenhum sobrevivente |

## Cenários e resultado real
Sonda própria, sem usar a grade do autor: projeto descartável no scratchpad, a CLI de cada versão (`git archive` de v0.50.4, 67aa9d5c e 3fb28763; as três com versão 0.50.4 no manifesto), cache `defasado` com `atual` 0.50.4 e `ultima` 999.0.0, `pr v1 --raiz <arranjo>`.

| Arranjo | 0.50.4 | develop | head |
|---|---|---|---|
| raiz; subpasta; clone em `.forge/wt` sem marcador | bloqueia | bloqueia | bloqueia |
| worktree ligada (em `.forge/wt`, noutra pasta, fora do projeto) | segue | bloqueia | bloqueia |
| clone em `.forge/wt` e a subpasta dele | segue | bloqueia | bloqueia |
| projeto sem o marcador | segue | bloqueia | bloqueia |
| marcador falso em subpasta | segue | bloqueia | bloqueia |
| marcador falso acima do projeto, com cache em dia | bloqueia | bloqueia | bloqueia |
| S1, subpasta dele, worktree dele dentro do projeto | bloqueia | segue | bloqueia |
| repo de dentro com cache vazio ou em dia | bloqueia | segue | bloqueia |
| repo dentro de repo de dentro; submódulo; link de fora para o repo de dentro | bloqueia | segue | bloqueia |
| worktree de outro repo dentro do projeto; clone do Forge dentro do projeto | bloqueia | segue | bloqueia |
| S2, marcador acima | bloqueia | segue | bloqueia |
| worktree com cache próprio atrasado e o principal em dia | bloqueia | segue | bloqueia |
| repo de dentro, uma correção atrás | avisa | segue | avisa |
| repo de dentro, cache de outra versão | segue | segue | avisa |
| worktree do repo de dentro, fora do projeto; link de dentro para repo externo | segue | segue | segue |
| repo de dentro do clone ou da worktree em `.forge/wt` (A1) | segue | segue | segue |
| repo de dentro sob subpasta marcada sem cache (A1) | segue | segue | segue |
| repo de dentro de um clone do projeto em `fora/`, e o próprio clone | segue | segue | segue |
| repo de dentro com marcador próprio | segue | segue | segue |
| repo externo sem marcador acima; projeto em dia; projeto sem cache | segue | segue | segue |
| Forge fora de projeto | avisa | avisa | avisa |

- O que o head bloqueia e a develop não, a 0.50.4 já bloqueava. O caso a notar é a worktree com cache próprio atrasado: o cache volta a ser lido e o mais grave decide.
- `FORGE_VERIFICAR_VERSAO=0` em S1 e S2: head e 0.50.4 bloqueiam; a develop só avisa.
- `entrega` foi sondado na forma antiga, com `--base` e `--base-sha`: head e 0.50.4 bloqueiam S1 e S2; a develop falha adiante, por não achar o pedido.
- A2: `Path.is_file` trocado por um que levanta `PermissionError` no `.forge/versao` acima do projeto. `avaliar_versao` na raiz: 0.50.4 bloqueio, develop bloqueio, head aviso. Não há Python 3.12 na estação e a sessão é root; a prova é simulada.

## Vermelho antes do verde
`forge-testes --vermelho 67aa9d5ca281 --modulos test_vd3_sem_marca`, rc=0:
```
vermelho: base=67aa9d5ca281 head=3fb28763dabc módulos=test_vd3_sem_marca (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-vd3-repo-aninhado.md
RepositorioDentroDoProjeto.test_cache_vazio_do_repositorio_de_dentro_nao_cala_o_projeto · H=ok · B=falha · prova (asserção)
RepositorioDentroDoProjeto.test_marcador_falso_acima_nao_solta · H=ok · B=falha · prova (asserção)
RepositorioDentroDoProjeto.test_marcador_que_nao_e_arquivo_nao_esconde_o_projeto · H=ok · B=falha · prova (asserção)
RepositorioDentroDoProjeto.test_projeto_em_dia_segue_calado · H=ok · B=ok · não prova (passa na base)
RepositorioDentroDoProjeto.test_s1_forge_check_pr_no_repositorio_de_dentro · H=ok · B=falha · prova (asserção)
RepositorioDentroDoProjeto.test_s2_marcador_acima_do_repositorio · H=ok · B=falha · prova (asserção)
RepositorioDentroDoProjeto.test_subpasta_e_worktree_do_repositorio_de_dentro · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=42; prova (asserção)=6
```

## Mutantes
Os jobs de mutação do CI no head (`rev=bdcf84d5`, o commit de merge do PR) valem pela ordem do brief; não rodei na estação. `v049-vd3-repo-aninhado`: 5 mortos; `v049-vd3-sem-marca-2`: 8 mortos; `v049-vd3-sem-marca-3`: 7 mortos. `forge-mutante --cobertura --base 67aa9d5c`, sem linha mudada descoberta:
```
coberta · bin/forge-check:13621 · tests/mutantes/v049-vd3-repo-aninhado.json · declarado, não provado
coberta · bin/forge-check:13625 · tests/mutantes/v049-vd3-sem-marca-2.json · declarado, não provado
```

## Não verificado
- Suíte inteira: só no CI.
- Python 3.12 local (A2 simulado) e usuário sem root.
- `hooks/parecer.py`, que também chama `avaliar_versao`: não sondado à parte.
