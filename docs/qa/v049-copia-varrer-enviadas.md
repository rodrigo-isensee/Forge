---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-enviadas
commit: ae59b7f13c4f11c48b2e7901bb9db213d397a3a9
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049, forge-copia varrer --enviadas (PR 1500, COPIA-LEVE-DISCO C10, E1.2329)

QA em cópia própria (`forge-copia clone --revisao`), no `Revisar-sha` `ae59b7f1` (a junção da develop sobre a entrega; o head do PR `35ba288b` soma só o parecer de review em `docs/reviews/`). Passada única, completa, sobre o diff de 12 arquivos contra a base `c54867d7`. Não há especificação de UX: as obrigações são as da seção "O que muda" do PR e do desenho do C10; cada uma vira ao menos um teste da classe `Enviadas`.

- ci: ae59b7f13c4f11c48b2e7901bb9db213d397a3a9 verde
`gh pr checks 1500` e check-runs do sha: 30 success e 5 skipped (push na develop), nenhum vermelho nem pendente fora de `bateria (espera parecer)`. Inclui suíte 10/10, `teto de pulados`, `instalação`, `catraca (conferência)` e os 8 jobs `mutação (specs do diff)`. Não rodei a suíte inteira.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `--seco` lista sem apagar nem registrar | `test_seco_lista_sem_apagar_e_sem_registro` | n/a | passou (vermelho na base) |
| `--apagar` solta e grava `enviadas`, caminho e sha do HEAD | `test_apagar_solta_e_registra_motivo_caminho_e_head` | registro antes do rename | passou (vermelho na base) |
| Ref remota velha e commit só no reflog seguram | `test_ramo_remoto_velho_e_commit_so_no_reflog_ficam` | E1.2177: só o ls-remote de agora conta | passou (vermelho na base) |
| PR aberto da branch, do HEAD ou do nome (8+ caracteres) segura | `test_pr_aberto_pela_branch_pelo_head_ou_pelo_nome_fica` | nome curto e nome longo | passou (vermelho na base) |
| Travas do `--apagar` valem iguais | `test_travas_do_apagar_valem` | sujo, stash, protegido, uso recente | passou (vermelho na base) |
| ls-remote ou gh falho ou fora do formato: sai 2, nada apagado | `test_gh_ou_ls_remote_falhando_aborta_tudo_sem_apagar` | saída vazia, rc diferente de zero | passou (vermelho na base) |
| Sem gravar o registro, a cópia fica | `test_sem_gravar_o_registro_nada_sai` | registro ilegível ou symlink | passou (vermelho na base) |
| git que decide falhando segura a cópia | `test_git_que_decide_falhando_segura` | HEAD ausente, rev-list falho | passou (vermelho na base) |
| Conferência de novo refaz o critério (commit e escrita na janela) | `test_commit_na_janela_que_sai_do_origin_fica`, `test_escrita_na_janela_fica_e_sem_registro` | janela entre a conferência e o rename | passou (vermelho na base) |
| Sem `--enviadas` o varrer não muda | `test_sem_enviadas_o_varrer_segue_igual_e_sem_registro` | regressão | passou (passa na base, esperado: guarda de não regressão) |
| Worktree não responde pelas branches do principal | `test_worktree_nao_responde_pelas_branches_do_principal` | worktree × clone | passou (vermelho na base) |
| `--enviadas` fora do `varrer` é recusado | `test_enviadas_fora_do_varrer_e_recusado` | n/a | passou (vermelho na base) |

## Cenários e resultado real
- Rodei a classe: `python3 -m unittest tests.test_forge_copia_varrer.Enviadas`, `Ran 13 tests`, `OK`.
- Vermelho antes do verde, `bin/forge-testes --vermelho c54867d7f55c47e1a8430942e5c2eb55e2634298 --modulos test_forge_copia_varrer`, saída 0:
  `vermelho: base=c54867d7f55c head=35ba288b8a6e módulos=test_forge_copia_varrer (restrito por --modulos)`
  `contagem: não prova (passa na base)=41; prova (asserção)=9; prova (exceção)=3` (os 12 testes novos de comportamento provam; o 13.º é a guarda de não regressão e os 40 restantes são anteriores).
- Cobertura de mutantes declarados: `bin/forge-mutante --cobertura --base c54867d7...` (`base=c54867d7... mb=c54867d7... rev=35ba288b...`): toda linha de guarda mudada tem mutante declarado; sem lacuna; as 3 specs antigas só foram realinhadas ao `de` novo (`spec editada`).
- Mutação: pela decisão do dono de 15/12 09:32, a prova é a dos 8 jobs `mutação (specs do diff)` do CI no `ae59b7f1`, todos verdes (`v049-copia-caminho-real`, `v049-copia-varrer-apagar-6`, `v049-copia-varrer-seco-3` e `v049-copia-varrer-enviadas` a `-5`, 40 mutantes novos). Não rodei mutação local.
- Leitura do diff contra as bordas: lista de vivos vazia segura toda cópia; HEAD ausente segura; `promocao*` fica; clone em `--detach` segue o mesmo critério; PR de fork com o mesmo nome segura a cópia (lado seguro). Não achei defeito.
- Não coberto, conhecido e declarado no PR: o limite de 1000 PRs do `gh pr list` (acima dele, um PR além do limite não seguraria a cópia pela branch; o HEAD e o nome seguram do mesmo jeito se o PR estiver na lista) e a rodada contra o GitHub real. Não bloqueia: o corte é rodado à mão pelo dono, com `--seco` antes.
- Acessibilidade e E2E de navegador: não se aplicam (CLI da fábrica). Janela de carga: não se aplica, não houve rodada de velocidade nem E2E.
