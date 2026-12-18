---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-at2-catraca-outra-base
commit: 7a751adf408dff41346352dded0651b8768cc116
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: v049-at2-catraca-outra-base (E1.2702, PR 1573, revalidação do delta da volta 2)

Os dois bloqueantes do parecer anterior (A1: PR fechado sem merge escapava; A2: o falso devolvia o que a plataforma não devolve) estão resolvidos no head `7a751adf`. O passo 6 do `bin/forge-fechar` lê os PRs pela lista da branch e recusa outro número com o mesmo `head.sha` em qualquer estado. Provei na API real que essa leitura devolve o PR fechado sem merge que o endpoint antigo não devolvia. Afrouxamento real: não (a volta só acrescenta guardas: lista por branch com `state=all`, `head.sha` conferido, rodada filtrada pela própria branch, nome codificado por `uri_enc`).

- ci: 7a751adf408dff41346352dded0651b8768cc116 verde

## Delta lido (`forge-check parecer delta`, intervalo `5999cc34..7a751adf`)
Domínio: `bin/forge-fechar`, fragmento do changelog, spec de mutantes, `tests/test_fechar.py`, `tests/test_fechar_checks_do_head.py`, `tests/test_forge_fechar.py`.
- Leitura nova: `pulls?head={owner}:<ref>&state=all&per_page=100` com `--jq` que filtra `.number != $pr_n and .head.sha == $remoto_sha`; falha de leitura para sem merge (M9). O `/` do nome volta literal, o resto fica codificado.
- Rodadas filtradas por `(.head_branch | @uri) == "$ref_enc"` (M64); `uri_enc` codifica byte a byte (só `A-Za-z0-9._~-` ficam), sem injeção do nome da branch no `--jq` nem na URL.
- Falso do `gh`: `commits/<sha>/pulls` agora devolve só aberto e mesclado, como a plataforma; `pulls?head=...` devolve todos, inclusive o fechado sem merge (A2).
- `test_forge_fechar.py`: só exclui `pulls?` do falso de API genérico; sem afrouxar asserção.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA2: 2.º PR fechado sem merge, mesmo sha, recusa | `test_pr_fechado_sem_merge_da_mesma_branch_e_sha_recusa_ca2` | PR fechado sem merge | passa no head; prova (vermelho) |
| CA2: o falso é fiel à plataforma | `test_falso_de_commits_pulls_nao_devolve_o_fechado_sem_merge` | endpoint antigo sem o fechado | passa; prova |
| CA2/CA1: rodada de PR aberto de outra branch com o sha copiado não conta | `test_rodada_de_pr_aberto_de_outra_branch_com_o_mesmo_sha_nao_conta` | `head_branch` | passa; prova |
| PR velho da mesma branch (outro `head.sha`) não recusa | `test_pr_de_outro_sha_da_mesma_branch_nao_conta` | sha diferente | passa; prova |
| Leitura vai à lista por branch e é só leitura | `test_leitura_dos_prs_do_sha_pede_a_lista_por_branch_e_so_leitura` | forma da chamada | passa; prova |
| Falha de leitura (HTTP 502) para sem merge | `test_leitura_dos_prs_do_sha_que_falha_para` | erro de API | passa |
| Corpus da plataforma (PR 1546) | `test_corpus_da_plataforma_o_fechado_sem_merge_so_vem_pela_lista_da_branch` | dado gravado da API real | passa; só documenta (não exercita o script), sem peso de prova |
| Aberto, mesclado, número menor/maior, só o próprio PR, CA1 | testes da volta 1 | estado e ordem | passam (CI 10/10) |

## Cenários e resultado real
- Vermelho: `bin/forge-testes --vermelho 5999cc34c37afffc6d6d9c03ed882e4aaab037ed --modulos test_fechar_checks_do_head`, rc=0; saída: `contagem: não prova (passa na base)=26; prova (asserção)=5` (os 5 testes novos/mudados provam; nenhum cai no head). A linha de cabeçalho `vermelho: base=… head=…` ficou fora do trecho que li, e o rc=0 é o veredito.
- Prova na API real (só leitura): `gh api 'repos/{owner}/{repo}/pulls?head={owner}:melhoria/v049-repo-codigo-brief&state=all&per_page=100'` devolve `#1546 closed develop 7771d4e6 null`: o PR fechado sem merge que `commits/<sha>/pulls` devolvia como 0. O nome com `/` literal funciona na plataforma.
- Mutantes M62, M63, M64 (e M12, M60, M61 reescritos): `bin/forge-mutante tests/mutantes/v049-at2-catraca-outra-base.json --base 5999cc34c37afffc6d6d9c03ed882e4aaab037ed` não rodou aqui: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`. Conferi a lista contra o diff: uma guarda mudada por mutante (lista por branch M62/M12, `head.sha` M63, `head_branch` M64, `.number != $pr_n and` M60/M61); sem linha de guarda sem mutante; M13 segue equivalente justificado. Evidência de mutação: check do CI `mutação (specs do diff) (tests/mutantes/v049-at2-catraca-outra-base.json)` verde no head (4m17s). Esse CI roda a spec inteira, não só o delta.
- CI no head (`gh pr checks 1573`, head remoto `7a751adf` quando li): suíte 1/10 a 10/10, `bateria (python 3.14)`, instalação, teto de pulados, mutação (lista e specs do diff), `catraca (conferência)` e `catraca` verdes; só `bateria (espera parecer)` pendente. O remoto andou depois para `9aace31c`, só com o parecer de segurança em `docs/security/`.
- Janela de carga: `cpu.pressure` indisponível na máquina; load1 ~6 em 4 CPUs na leitura; não há E2E nem medida de velocidade neste pedido.
- Fora do domínio, não relido: review e segurança.

## Não bloqueante (já aberto)
- A3 do parecer anterior (o passo de promoção chama `checks_do_head_verdes` sem `prova`) segue fora do escopo do cartão, como cartão próprio, sem bloquear.
