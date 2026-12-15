---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-volta-pareceres
commit: 2f87f656d072078c75c24f5010230246335ed299
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 entrega na volta (E1.2144, PR 1486)

Código testado: o commit 084a6346 (`parecer_publicado_na_volta` em `bin/forge-check`, 1 função e 1 linha de uso, mais 18 testes e 16 mutantes). Plano nascido da E1.2137 (os três casos reais dos PRs 1473, 1480 e 1462 e o ramo de falha de cada condição da guarda).

- ci: 2f87f656d072078c75c24f5010230246335ed299 verde

`gh pr checks 1486` no head 2f87f656 (run 49361847594): verde (suíte 10 partes, instalação, verificações longas, passos, pareceres, teto de pulados, catraca (conferência)); fora `catraca` (espera o rótulo) e `bateria (espera parecer)` (espera este parecer). A seção da volta 1 está no fim; o texto acima é da 1.ª rodada (commit 084a6346).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Caso real PR 1473 (volta sem conferida, autor tech-lead) | test_pr_1473_sem_conferida_aceita_os_publicados | intervalo desde a base; review só com parecer trazido | passou; cai na base (vermelho) |
| Caso real PR 1480 (volta desde a conferida) | test_pr_1480_volta_desde_a_conferida | intervalo desde a conferida | passou; cai na base |
| Caso real PR 1462 (autor qa, volta desde a conferida) | test_pr_1462_autor_qa_volta_desde_a_conferida | papel autor com parecer trazido (E50.6) | passou; cai na base |
| Sem publicação no registro não ancora | test_sem_publicacao_segue_fora | registro vazio | passou |
| Texto mudado depois do publicar não ancora | test_texto_mudado_depois_da_publicacao_segue_fora | sha256 do texto | passou |
| Pedido, tipo, branch, veredito, frontmatter errados | test_publicado_com_outro_pedido, _outro_tipo, _de_outra_branch, _sem_veredito, _sem_frontmatter (segue_fora) | cada campo do frontmatter | passou |
| `commit:` curto, no Base-sha ou fora da branch | test_commit_curto, test_commit_no_base_sha, test_commit_fora_da_branch (segue_fora) | sha40, limite inferior (base), fora da história | passou |
| Papel autor sem parecer trazido, e sem autor lido | test_papel_autor_sem_parecer_trazido, test_sem_autor_lido_so_com_o_parecer_trazido | E50.6, conjunto vazio de autores (falha fechada) | passou |
| Fora da etapa de código não ancora | test_fora_da_etapa_de_codigo_nao_ancora | etapa pr | passou |
| Registro por link recusado | test_registro_por_link_segue_fora | pasta de controle por link | passou |
| Veredito trocado sobre o mesmo commit | test_veredito_trocado_sobre_o_mesmo_commit_segue_fora | reprovado depois aprovado em X | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 106623e7c6f30a92ed91c05ccb777caffc69e035 --modulos test_forge_check_entrega`, rc=0:

```
vermelho: base=106623e7c6f3 head=084a63465a31 módulos=test_forge_check_entrega (restrito por --modulos)
test_pr_1462_autor_qa_volta_desde_a_conferida · H=ok · B=falha · prova (asserção)
test_pr_1473_sem_conferida_aceita_os_publicados · H=ok · B=falha · prova (asserção)
test_pr_1480_volta_desde_a_conferida · H=ok · B=falha · prova (asserção)
test_sem_autor_lido_so_com_o_parecer_trazido · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=39; prova (API ausente)=1; prova (asserção)=3
```

Os três casos reais caem na base e passam no head. Os 14 testes do ramo de falha da `VoltaComPortaoRetomado` passam na base por desenho (a base já recusa tudo): quem os prova é a mutação, abaixo.

## Mutação (a lista confere com o diff)
`bin/forge-mutante --cobertura --base 106623e7c6f30a92ed91c05ccb777caffc69e035`: toda condição mudada tem mutante declarado (linhas 3726, 3728, 3730, 3732, 3738, 3742 e 4395 de `bin/forge-check`). A saída pediu `--processos`; rodei as duas specs numa vez só (`--processos 2`; o semáforo da máquina deu "folga", rodada sem a vez):

```
forge-mutante: pedido=v049-entrega-volta-pareceres rev=084a63465a31 spec=13e32ce726bb... spec=84bcb22c561063552af74aa092a166bdf696260bbb527b06b0e5759e063447b3
16 mutantes, todos "morreu": bin/forge-check:4395 (uso na linha de entrega), 3728 (tipo, branch, pedido), 3730 (veredito e commit na branch), 3732 (papel autor e parecer trazido), 3738 (registro), 3740 (recusa do registro), 3742 (veredito trocado), 3726 (frontmatter)
rc=0
```

Nenhum sobrevivente, nenhum equivalente declarado.

## Sonda do QA (bordas fora da lista do autor)
Em cópia descartável (arquivo removido, nada commitado), com o fixture do autor: parecer de review da volta publicado com `commit:` do código antigo X1 (ancestral, adiante do Base-sha, texto publicado), com o código da volta X2 adiante: a entrega diz `escopo: fora (parecer não conferido ou superado) docs/reviews/x.md`. O publicado não ressuscita o parecer sobre código superado. Parecer de QA com `commit:` X1 sobre o veredito reprovado de X1 também segue fora (veredito trocado).

## Janela de carga
`cpu.pressure` não existe neste cgroup; `cpu.stat` no início (usage_usec 47854268038) e no fim (48288971232, throttled_usec 10715807101 ao final): rodada dos vermelhos e mutantes com 1m45 e cerca de 3 min, sem recusa por carga do `forge-mutante`.

## Limites do que testei
A autenticidade do registro `.forge/pareceres-publicados.jsonl` (quem pode gravá-lo) é do domínio da segurança, não do QA. Os três PRs reais não foram reexecutados contra a função: o intervalo e o papel autor de cada um foram reproduzidos nos fixtures.

## Revalidação da volta 1 (E1.2175, head 2f87f656, só o delta 83b96c60..2f87f656)
Delta lido: `superado_na_pasta` (nova, S1, segurança A1), a leitura do frontmatter pelo texto normalizado com a recusa quando o CR o muda (S2, A2), 9 testes novos em `VoltaComPortaoRetomado`, specs de mutantes -3 e -4 e ajuste da -2. O remoto avançou depois (d1415bec: só `docs/reviews` e `docs/security`); o código é o mesmo.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S1: aprovado de X2 copiado para outro arquivo depois de rodada reprovada de X3 | test_s1_aprovado_superado_copiado_para_outro_arquivo_segue_fora | `commit:` de outra versão da pasta de que X é ancestral próprio; o reprovado de X3 no nome original segue anexo | passou; cai na base |
| Versão de outra `branch:` (substring) não supera | test_versao_de_outra_branch_nao_supera | igualdade exata da branch | passou; o mutante da igualdade de branch (bin/forge-check:3767) morre |
| `commit:` curto não supera | test_commit_curto_de_outra_versao_nao_supera | sha40 | passou; o mutante do sha40 (bin/forge-check:3767) morre |
| Registro sem frontmatter não supera nem quebra | test_versao_sem_frontmatter_nao_supera | frontmatter vazio | passou; o mutante do frontmatter vazio da versão (bin/forge-check:3765) morre |
| `commit:` desconhecido conta como superado | test_commit_desconhecido_de_outra_versao_supera | merge-base que falha (falha fechada) | passou; cai na base |
| `rev-list` e `grep` que falham contam como superado | test_superado_com_git_que_falha_conta_como_superado | git que falha, `de` que não resolve | passou; cai na base |
| S2: CR no fechamento do frontmatter | test_s2_cr_no_fechamento_do_frontmatter_segue_fora | frontmatter bruto diferente do normalizado | passou; o mutante da recusa por CR (bin/forge-check:3732) morre |
| S2: CR antes do `commit:` | test_frontmatter_que_o_cr_muda_segue_fora | idem | passou; o mutante da recusa por CR (bin/forge-check:3732) morre |
| CRLF integral normalizado ainda ancora | test_crlf_publicado_normalizado_ancora | texto commitado em CRLF | passou; o mutante da leitura do texto normalizado (bin/forge-check:3729) morre |

### Vermelho antes do verde
`bin/forge-testes --vermelho 83b96c60 --modulos test_forge_check_entrega`: `contagem: não prova (passa na base)=49; prova (API ausente)=1; prova (asserção)=2`. Provam o S1 (asserção), o commit desconhecido (asserção) e o git que falha (API ausente). Os testes de S2 e o do CRLF passam na base 83b96c60 (lá o caso já saía fora por outro caminho): não têm vermelho; a prova de que guardam a linha nova é a mutação (os mutantes de bin/forge-check:3729 e 3732 morrem). Fica como limite, sem achado.

### Mutação (`--base 83b96c60`, os 4 specs, `--processos 2`, rc=0, semáforo da máquina com folga)
```
base=83b96c605210ba28245382dfc9568b55b59edbf2 mb=83b96c605210ba28245382dfc9568b55b59edbf2 rev=2f87f656d072
27 mutantes das 4 specs, todos "morreu" (um deles, o do frontmatter vazio da versão, por erro do teste declarado sob o mutante, que passa sem ele)
```
`bin/forge-mutante --cobertura --base 83b96c60`: toda condição mudada (linhas 3730, 3732, 3746, 3758, 3761, 3765, 3767, 3769) tem mutante declarado. Nenhum sobrevivente, nenhum equivalente.

### Janela de carga
`cpu.pressure` ausente; `cpu.stat` usage_usec 78296989671 no início e 80369975662 no fim; throttled_usec 13244404167 e 13274145533. Duas recusas do `forge-mutante` por carga (load1/nproc acima do teto) foram repetidas até a rodada com folga.

### Resultado
S1, S2 e o ramo de falha de cada guarda nova estão provados por teste e mutante. Sem achado, sem bug novo.
