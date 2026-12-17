---
tipo: qa
contrato: 1
pedido: release-0.50.1
branch: melhoria/release-0501-catraca-so-pareceres
commit: 78bf347d4bd575e67b39749fe7885bee2908fda7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: release-0.50.1 (PR 1570, E3.12)

- ci: 78bf347d4bd575e67b39749fe7885bee2908fda7 verde

Comentário: `gh pr checks 1570` no head `78bf347d`: todos os checks concluídos e verdes (suíte 10/10 partes, bateria em partes, instalação, mutação das 4 specs do diff, `catraca` e `catraca (conferência)`); só ficam `skipping` os de push na develop. Escopo: o diff é `bin/forge-check` (+65: `aq5_no_pr_so_de_pareceres`, `pr_so_de_pareceres`, `pareceres_do_pr`, `tipo_da_pasta`), a classe `AQ5PrSoDePareceres` (16 testes), 3 specs de mutantes, a spec G5 ajustada e o fragmento do changelog. Mexe numa guarda do AQ-5 (afrouxa, com o rótulo `afrouxa-regra` no PR).

## Provas
- Testes à mão: `python3 -m unittest tests.test_forge.AQ5PrSoDePareceres` · 16 testes, OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho f38d1d3f712f285e5cf9fedbf902d103ae346a3d --modulos test_forge.AQ5PrSoDePareceres` · `vermelho: base=f38d1d3f712f head=78bf347d4bd5 módulos=test_forge.AQ5PrSoDePareceres`; os 16 testes `H=ok · B=erro · prova (API ausente)`; `contagem: prova (API ausente)=16`.
- Cobertura dos mutantes: `bin/forge-mutante --cobertura --base f38d1d3f` · toda linha de guarda mudada coberta (M1 a M20 em 3 specs; `bin/forge-check:4132` a `4161` com `coberta`); a única outra linha é `spec editada · tests/mutantes/v0479-guardas-0-47-12.json` (G5, que só acompanha a nova linha do `veredito_do_parecer`).
- Mutantes: a rodada local do `bin/forge-mutante` não rodou (`a máquina está acima do teto: load1/nproc 1.00 no teto 0.75`; nada executado, sem veredito local). Vale o CI do mesmo head: `mutação (specs do diff)` verde para `release-0501-catraca-so-pareceres.json`, `-2.json`, `-3.json` e `v0479-guardas-0-47-12.json`. Mutante sobrevivente: nenhum no CI.
- Janela de carga: não é rodada de velocidade nem E2E; n/a.

## Critério → teste → resultado
O pedido é de controle sem `CA-n` de UX; as obrigações vêm do escopo da E3.8 (opção b do AQ-5) e dos ataques A1 a A14 da E3.5.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Commit só de parecer do PR sem código vale no AQ-5 e no veredito (caso do PR 1567) | `test_pr_so_de_pareceres_vale_no_aq5_e_no_veredito` | PR sem commit de código | passou |
| Sem `base`, vale a recusa de hoje | `test_sem_base_a_recusa_de_hoje` | base ausente | passou |
| Commit de código no PR recusa (A1, A5) | `test_a1_e_a5_commit_de_codigo_no_pr` | 1 commit de código no PR | passou |
| Arquivo fora de parecer recusa (A2) | `test_a2_arquivo_livre_que_nao_e_parecer` | pasta livre | passou |
| `riscos-aceitos` fica de fora (A3) | `test_a3_riscos_aceitos_fica_de_fora` | parecer não aprovado e pasta de riscos | passou |
| Merge no PR recusa (A4) | `test_a4_merge_no_pr` | commit de merge | passou |
| Nome, modo e frontmatter (A6, A7, A8) | `test_a6_a7_a8_nome_modo_e_frontmatter` | nome fora da forma, modo, branch, pedido, tipo | passou |
| Parecer da develop apagado e regravado, ou symlink trocado (A8) | `test_a8_parecer_da_develop_apagado_e_regravado`, `test_a8_symlink_da_develop_trocado_por_parecer` | D e modo 120000 | passou |
| `commit:` fora do head do PR (A9) | `test_a9_commit_fora_do_head` | commit não ancestral | passou |
| `sha a revisar` diferente do merge-base (A10) | `test_a10_r_do_sha_a_revisar_diferente_do_merge_base` | R diferente do merge-base | passou |
| `commit:` fora da forma (A11) | `test_a11_commit_fora_da_forma` | não é sha40 | passou |
| `commit:` igual ao head ou acima do teto (A13) | `test_a13_commit_igual_ao_head_ou_acima_do_teto` | x igual ao head, teto | passou |
| `branch:` ausente não vale | `test_branch_ausente_no_parecer_e_nos_arquivos_nao_vale` | campo vazio | passou |
| PR sem código mas com commit fora de parecer: motivo dito sem a dica da base (A14) | `test_a14_kanban_no_pr_sem_a_dica_do_commit_da_base` | commit kanban no PR | passou |
| Git que falha não vale | `test_git_que_falha_nao_vale` | erro de git | passou |
| Guarda G5 do AQ-5 segue barrando o head com parecer paralelo | spec `v0479-guardas-0-47-12.json` G5 (CI) | head com pareceres paralelos | passou (CI) |
