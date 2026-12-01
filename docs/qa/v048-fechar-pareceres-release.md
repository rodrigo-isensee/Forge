---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-pareceres-release
commit: 00fd97369686da26e079a9e82631dd909ab90504
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048-fechar-pareceres-release (E14.1127, PR 1109)

- ci: 00fd97369686da26e079a9e82631dd909ab90504 verde

`gh pr checks 1109` no head: suíte partes 1 a 10, instalação, passos, python 3.14, verificações longas, teto de pulados, pareceres, catraca e catraca (conferência) verdes; só `bateria (espera parecer)` pendente (espera este parecer). Os runs 46682260896 e 46697673000 têm `headSha` igual ao Revisar-sha.

## Critério → teste → resultado
Obrigação: ENTREGA-RECONHECE-PARECER-DE-RELEASE (head de PR mesclado por squash vem de `refs/pull/<n>/head`, lido sem ref nova).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| commit do parecer só no frontmatter, via refs/pull | `test_commit_do_parecer_vem_do_refs_pull_sem_ref_nova` | pasta sem parecer não encerra a leitura; nenhuma ref criada | passou |
| commit fora do frontmatter não conta | `test_commit_fora_do_frontmatter_nao_conta_e_nada_le_os_prs` | corpo do parecer; zero sha = zero ls-remote | passou |
| `parecer conferido` do Histórico | `test_parecer_conferido_do_historico_vem_do_refs_pull` | fonte do Histórico + frontmatter juntas | passou |
| sha sem PR não usa a refspec padrão | `test_sha_sem_pr_nao_busca_a_refspec_padrao` | lista de refs vazia | passou |
| falha do ls-remote avisa e segue pelo sha40 | `test_leitura_dos_prs_que_falha_avisa_e_segue_pelo_sha` | origin inacessível | passou |
| falha do fetch avisa e segue | `test_busca_dos_prs_que_falha_avisa_e_segue_pelo_sha` | fetch recusado | passou |
| promoção (P2) busca o head do PR da marca | `PromoverComParecerPreSquash.test_p2_busca_o_head_do_pr_da_marca` | release-<versão> pré-squash | passou |

## Execução
- Local, no head: `python3 -m unittest tests.test_fechar_pareceres_release` -> `Ran 7 tests ... OK` (rodado por mim; não o log do autor). Nota: com `-I` o módulo `tests` não carrega; sem `-I` roda.
- Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_fechar_pareceres_release`):
```
vermelho: base=37048f5afe61 head=00fd97369686 módulos=test_fechar_pareceres_release (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v048-fechar-pareceres-release.md
... test_busca_dos_prs_que_falha_avisa_e_segue_pelo_sha · H=ok · B=falha · prova (asserção)
... test_commit_do_parecer_vem_do_refs_pull_sem_ref_nova · H=ok · B=falha · prova (asserção)
... test_commit_fora_do_frontmatter_nao_conta_e_nada_le_os_prs · H=ok · B=ok · não prova (passa na base)
... test_leitura_dos_prs_que_falha_avisa_e_segue_pelo_sha · H=ok · B=falha · prova (asserção)
... test_parecer_conferido_do_historico_vem_do_refs_pull · H=ok · B=falha · prova (asserção)
... test_sha_sem_pr_nao_busca_a_refspec_padrao · H=ok · B=falha · prova (asserção)
... PromoverComParecerPreSquash.test_p2_busca_o_head_do_pr_da_marca · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=6
```
O teste que passa na base é negativo (o código novo não pode ler fora do frontmatter nem chamar o ls-remote sem sha); seus mutantes M1 e M3 o matam, então ele guarda a regra nova. Aceito.
- Mutantes (`bin/forge-mutante`, por spec de pedido):
```
forge-mutante: pedido=v048-fechar-pareceres-release rev=00fd97369686 (2 specs)
M1 morreu · bin/forge-fechar:778    M2 morreu · :779    M3 morreu · :783
M4 morreu · :785    M5 morreu · :786    M6 morreu · :789
M7 morreu · :376    M8 morreu · :379    M9 morreu · :378
forge-mutante: pedido=v048-limpeza-mp6-3 rev=00fd97369686
M17 :896  M18 :898  M19 :895  M20 :375  M21 :378  M22 :820  M23 :381  M24 :885  (todos morreu)
```
- M21 realinhado: o `de` passou a `[ "$nomes" != 1 ] || {`, que é a linha nova de `remoto_exato`; morreu. Os 9 mutantes novos e os 8 da spec realinhada morreram, sem sobrevivente.
- `--cobertura --base 37048f5a...`: `não coberto: bin/forge-fechar` sem linha Python (o arquivo é bash, fora do analisador). Conferi a mão: cada condição de shell mudada no diff (`--prs`, `nomes != 1`, `nomes != 2`, `|| true`, `awk` do frontmatter, `$# -gt 0`, falha do ls-remote, `-n "$refs"`, falha do fetch) tem mutante. As chamadas novas em `promover_marca` e `buscar_pareceres_citados` não são condição e são cobertas pelos testes de P2 e do Histórico (vermelho na base).
- Diff contra a develop: `bin/forge-fechar`, 2 specs de mutantes, o teste, o fragmento de changelog e a spec `v048-limpeza-mp6-3`. Sem escopo fora da obrigação.
- Nenhum teste pulado; nada instável observado. Sem gatilho de segurança.
