---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-limpar-worktree
commit: 122b4b26fd8d13752cb42ef0e165437911abead2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 (E1.2994, PR 1603, WORKTREE-REMOVE-LIMPAR-E-FECHAR corte 2)

- ci: 122b4b26fd8d13752cb42ef0e165437911abead2 verde
O `gh api .../commits/122b4b26.../check-runs` do mesmo sha: tudo `success` ou `skipped`, fora `catraca` e `catraca (conferência)` (vermelhas só pelo afrouxa-regra do título, que espera o rótulo do dono) e `bateria (espera parecer)` (pendente até os pareceres). No mesmo sha o check `mutação (specs do diff) (tests/mutantes/v049-fechar-limpar-worktree.json)` passou.

## Achados
- A1 (recomendado) docs/qa/v049-fechar-limpar-worktree.md:1 · o `forge-mutante` local recusou duas vezes por carga (load1/nproc 1.00, teto 0.75); os dois mutantes valem pelo check de CI do mesmo sha e pelo vermelho abaixo, e o rerun local fica para quando a carga baixar.

## Critério → teste → resultado
Sem `docs/ux/` nem `CA-n` neste pedido: as obrigações vêm do cartão (WORKTREE-REMOVE-LIMPAR-E-FECHAR corte 2) e do escopo da E1.2993.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O passo 7 tira a worktree só pelo `forge-copia limpar`, sem `worktree remove` nem `prune` | `test_fechar_limpar_worktree.LimparWorktree.test_worktree_sai_pelo_forge_copia_sem_worktree_remove_nem_prune` | nenhuma chamada de remove/prune; 1 chamada ao forge-copia | passou (cai na base) |
| Link trocado no lugar da pasta: o alvo não é apagado e a worktree fica pendente (código 3) | `...test_link_trocado_para_outra_pasta_nao_apaga_o_alvo` | caminho real diferente do registrado | passou (cai na base) |
| `--sem-limpar` imprime `forge-copia limpar <worktree>` e nenhum `worktree remove` | `...test_sem_limpar_imprime_o_forge_copia_limpar_da_worktree` | pendência sem comando antigo | passou (cai na base) |
| Órfão (diretório ausente) termina com código 3 e sem prune, `forge-copia` nem é chamado | `test_fechar_orfao.Teste.test_c3_diretorio_ausente_imprime_prune_sem_rodar_nem_remover` | diretório ausente | passou (cai na base) |
| Registro órfão de outra worktree fica, sem prune | `test_fechar_orfao.Teste.test_c3_registro_orfao_de_outra_worktree_fica_sem_prune` e `test_fechar_prune_sandbox...test_remocao_que_da_certo_nao_poda_o_registro_orfao_de_outra_sessao` | prune do repositório todo | passou (caem na base) |
| Worktree travada com o diretório de pé fica pendente, sem prune, com o motivo no stderr | `test_fechar_orfao.Teste.test_worktree_que_o_forge_copia_deixa_com_o_diretorio_presente_fica_pendente_sem_prune` | `git worktree lock` real | passou (cai na base) |
| Comandos pendentes escapam nome com espaço e `;` | `test_fechar_orfao.Teste.test_c3_comandos_pendentes_escapam_o_nome_da_branch_e_o_caminho_da_worktree` | caminho com espaço e `;` | passou (cai na base) |
| Metadados presos pelo sandbox viram registro, sem pendência | `test_fechar_prune_sandbox.Teste.test_metadados_presos_pelo_sandbox_viram_registro_sem_pendencia` | texto do registro | passou (cai na base) |
| Guardas novas (`:1067`, passa ao forge-copia com o diretório de pé) e a de `:2991` (`--sem-limpar` imprime o comando) | `tests/mutantes/v049-fechar-limpar-worktree.json` | cada guarda trocada por `true` | CI do mesmo sha: passou; local: sem veredito (recusa por carga) |

## Cenários e resultado real
**Vermelho antes do verde** (`forge-testes --vermelho edd14bfe63fb3fe6a448c42d68f292305d96a69b --modulos test_fechar_limpar_worktree,test_fechar_orfao,test_fechar_prune_sandbox`, rodado por mim, 297 s):
```
vermelho: base=edd14bfe63fb head=9f9c2d4f96f9 módulos=test_fechar_limpar_worktree,test_fechar_orfao,test_fechar_prune_sandbox (restrito por --modulos)
revertidos à base: bin/forge-fechar, bin/forge-testes, changelog.d/v049-fechar-limpar-worktree.md, docs/fechamento-integrador.md, docs/reviews/v049-fechar-limpar-worktree.md
contagem: não prova (passa na base)=13; prova (asserção)=10
```
Os 3 testes novos de `test_fechar_limpar_worktree` provam (H=ok, B=falha). Dos 23 testes dos 3 módulos, nenhum cai no HEAD (H=ok em todos), 10 provam; os 13 que passam na base são anteriores à entrega e não mudam de valor (nenhum teste novo ou trocado está entre eles). Código testado: 122b4b26; o HEAD local 9f9c2d4f só soma o commit do parecer de review, em `docs/reviews/`.

**Mutantes do arquivo de specs:** `bin/forge-mutante --processos 1 tests/mutantes/v049-fechar-limpar-worktree.json`, duas tentativas: recusado, "o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado". Não é sobrevivente nem morte: sem veredito local. A lista cobre as duas linhas de guarda mudadas no diff (`bin/forge-fechar:1067` e `:2991`); as demais trocas do diff são texto de comando impresso, coberto pelos testes trocados acima, e o conjunto de testes dos mutantes é o mesmo que passou no CI do sha.

**Órfão com código 3:** `test_c3_diretorio_ausente_imprime_prune_sem_rodar_nem_remover` confere o código 3, a linha `limpeza: remota=ok worktree=pendente branch=pendente`, `marcas("git worktree prune") == []` e o log terminando em `fim: código 3`.

**Carga (cgroup, sem `cpu.pressure` no kernel; `cpu.stat`):** início 04:30:52 UTC, `usage_usec 102270125152`, `nr_throttled 173632`, `throttled_usec 16596561135`; fim da tentativa de mutante 04:36:07 UTC, `usage_usec 103527230154`, `nr_throttled 176775`, `throttled_usec 16903243663`. Máquina com carga alta e CPU estrangulada: só rodei os 3 módulos afetados; a suíte inteira é a do CI (check-runs do mesmo sha, acima).

**Acessibilidade e E2E de navegador:** n/a (script de linha de comando, sem tela).

**Limites desta passada:** o A1 do review (`bin/forge-fechar:1091`, pendência `forge-copia limpar` para worktree fora da pasta das cópias, que o comando recusa) não foi reproduzido por mim; leio o achado dele como recomendado, concordo e não o promovo.
