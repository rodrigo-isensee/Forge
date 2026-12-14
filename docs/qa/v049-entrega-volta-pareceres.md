---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-volta-pareceres
commit: 084a63465a31e320354d8734ab44fea2d8854a4c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 entrega na volta (E1.2144, PR 1486)

Código testado: o commit 084a6346 (`parecer_publicado_na_volta` em `bin/forge-check`, 1 função e 1 linha de uso, mais 18 testes e 16 mutantes). Plano nascido da E1.2137 (os três casos reais dos PRs 1473, 1480 e 1462 e o ramo de falha de cada condição da guarda).

- ci: 084a63465a31e320354d8734ab44fea2d8854a4c verde

`gh pr checks 1486` no head: tudo verde (suíte 10 partes, instalação, verificações longas, passos, pareceres, teto de pulados, catraca (conferência)); pendentes só `bateria (espera parecer)`, que espera este parecer. Os runs 49327048381 e 49328851354 são do sha do head.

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
