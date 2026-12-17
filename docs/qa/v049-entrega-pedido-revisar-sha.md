---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-pedido-revisar-sha
commit: 895f0bc6e5ea9e2bab43668ad662e9093f387b78
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: v049 (E1.2631, PR 1568, regra por commit do registro de bug do QA)

Escopo testado: `0984fc3e..895f0bc6` (`bin/forge-check`, duas specs em `tests/mutantes/`, 21 testes novos em `tests/test_forge.py`, fragmento de changelog). Os dois commits de parecer depois do `commit:` (review e segurança) só mexem em `docs/reviews/` e `docs/security/`.

- ci: 895f0bc6e5ea9e2bab43668ad662e9093f387b78 verde
O run `CI` 50043966058 do `895f0bc6` concluiu `success`: suíte 10 partes, `bateria (passos)`, `bateria (pareceres)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `mutação (specs do diff)` das duas specs, `teto de pulados`, `catraca (conferência)`. No head atual (`4fce5218`, só parecer) o CI ainda está na fila (`gh pr checks 1568`: pendentes); os runs do `895f0bc6` não foram cancelados.

## Critério → teste → resultado
O pedido (E1.2612) não tem especificação de UX nem contrato de API; as obrigações são as do próprio E1.2612 e os ataques do E1.2611. Cobertura por obrigação, uma classe (`BugDoQaSemConferida`, 21 testes).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Caso real do PR 1566: 2 commits sobre Revisar-sha diferentes passam, Desde = Base-sha | `test_caso_real_pr_1566_dois_commits_sobre_revisar_sha_diferentes` | mais de um Revisar-sha; o Revisar-sha não vira o Desde | passou |
| Âncora só vale de brief selado de QA, da mesma branch e do mesmo pedido | `test_brief_de_review_ou_seguranca_nao_ancora`, `test_brief_de_outra_branch_nao_ancora`, `test_brief_de_outro_pedido_nao_ancora`, `test_brief_nao_selado_ou_adulterado_nao_ancora` | papel, branch, pedido, selo | passou |
| Revisar-sha fora da base e ancestral do commit | `test_revisar_sha_fora_da_ancestralidade_nao_ancora`, `test_revisar_sha_na_base_nao_ancora`, `test_registro_criado_antes_do_revisar_sha_recusa` | não ancestral, já na base, criado antes | passou |
| O commit traz o parecer de QA certo (tipo, branch, pedido, veredito, `commit:`) | `test_commit_sem_o_parecer_de_qa_certo_recusa`, `test_parecer_com_frontmatter_de_outro_tipo_branch_pedido_ou_veredito_recusa`, `test_frontmatter_no_proprio_registro_nao_e_o_parecer` | cada campo do frontmatter | passou |
| Commit só de `docs/qa/`; merge só sem resolução à mão; ramo lateral não se esconde | `test_commit_misto_com_codigo_recusa`, `test_ramo_lateral_escondido_por_merge_recusa`, `test_merge_sem_resolucao_a_mao_passa_e_lateral_conferido` | commit misto, `--full-history`, merge | passou |
| Registro é arquivo comum no head | `test_registro_apagado_ou_symlink_recusa` | apagado, symlink | passou |
| Pasta parecida e nome com controle recusam | `test_pasta_parecida_recusa`, `test_nome_com_controle_recusa` | prefixo parecido, caractere de controle | passou |
| Barreira do E50.6 (qa autor da volta, ou sem autor, só com o parecer trazido) | `test_qa_autor_da_volta_sem_parecer_conferido_recusa`, `test_barreira_do_autor_da_volta_e_registro_sem_commit` | autor qa, nenhum autor, registro sem commit | passou |
| Só nas etapas de código; a forma posicional segue recusando Desde não selado | `test_so_nas_etapas_de_codigo`, `test_forma_posicional_segue_recusando_desde_nao_selado` | etapa, forma | passou |

## Execução
- Dirigida, no `895f0bc6` (árvore do head, só parecer a mais): `cd tests && python3 -m unittest test_forge.BugDoQaSemConferida` → `Ran 21 tests in 42.559s`, `OK`.
- Vermelho antes do verde: `bin/forge-testes --vermelho 0984fc3e... --modulos test_forge --prazo 560` voltou `test_forge · sem veredito (prazo...)`, `rc=2` (o módulo é grande demais para o prazo; não vale como vermelho, e o registro fica aqui). Prova manual no lugar: cópia do head com `bin/forge-check` trocado pelo da base, mesma classe → `Ran 21 tests`, `FAILED (failures=3, errors=2)`: caem `test_caso_real_pr_1566_dois_commits_sobre_revisar_sha_diferentes`, `test_merge_sem_resolucao_a_mao_passa_e_lateral_conferido`, `test_so_nas_etapas_de_codigo` (aceites que a base recusa) e dão erro `test_barreira_do_autor_da_volta_e_registro_sem_commit`, `test_frontmatter_no_proprio_registro_nao_e_o_parecer`. Os outros 16 são recusas, que a base já fazia por não conhecer a regra; quem as protege contra a regra nova é a mutação abaixo.
- Cobertura de guarda: `bin/forge-mutante --cobertura --base 0984fc3e...` lista `bin/forge-check:4190`, `4192`, `4194`, `4197`, `4204`, `4208`, `4211` como cobertas por mutante declarado; a única isenta é a linha `4500` (equivalente declarado: com conferida o E62.1 da linha de cima já aceita o que a regra aceitaria), que também tem 4 mutantes. Nenhuma linha de guarda mudada sem mutante.
- Mutação: `bin/forge-mutante tests/mutantes/v049-entrega-pedido-revisar-sha.json tests/mutantes/v049-entrega-pedido-revisar-sha-2.json --processos 2` → 25 mutantes (13 + 12), os 25 `morreu`, nenhum sobrevivente, nenhum sem veredito (um morreu por erro do teste declarado sob o mutante, com o teste verde sem ele). Sem linha `base=`: 1ª rodada, spec inteira. O CI repete a rodada no head (`mutação (specs do diff)` verde nas duas).
- Janela de carga (cgroup, `cpu.stat`; sem `cpu.pressure`): no início da rodada de mutantes o semáforo recusou uma vez por carga (`load1/nproc 1.00`, teto 0.75); na 2.ª tentativa `load1/nproc 0.00`, 12,2 GB livres, rodada liberada. Os números de `usage` e `throttled` do `cpu.stat` são acumulados do contêiner desde o início, sem janela útil por diferença; a rodada decisiva de suíte e mutantes é a do CI, e estas execuções locais são dirigidas e curtas.

## Bordas fora do escopo do QA
Acessibilidade, E2E e contrato de API: não se aplicam (ferramenta de linha de comando, sem UX nem API). Segurança: parecer próprio (`docs/security/`), não declarado aqui. Achado A1 do review (classe herda de `Conferencia` por import no meio do arquivo) é recomendação de organização do teste; não reabre o QA.
