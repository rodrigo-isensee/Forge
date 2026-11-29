---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-pr-pareceres-da-branch
commit: 14d80c85205c4154f8ee1cd8ff99a8bc43c1d5d7
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 pareceres da branch do PR (#978, classe C, E14.95, volta 1, delta b171fa4e..501d68aa)

Os quatro achados da 1ª rodada estão resolvidos no delta: A1 e A2 (as duas falhas da suíte) passam, M5 e M12 morrem pela asserção e a contagem de testes do PR bate (7). Nada foi afrouxado.

- ci: 501d68aa964687611cf48d567a276e9b22224f9d verde

## Provas
- CI do head: `gh pr checks 978`, suíte partes 1/5 a 5/5, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `instalação`, `teto de pulados` e `árvore já provada na develop` verdes; `bateria`, `bateria (pareceres)`, `catraca` e `catraca (conferência)` esperam parecer ou rótulo, fora da conta.
- A1: `revalida_do_parecer` do `parecer_delta` agora usa `branch_do_pr` (bin/forge-check:4223), a mesma do `pr`. A regra antiga segue coberta: `test_fora_da_branch_de_trabalho_revalida_pelo_diff_literal` roda o mesmo cenário com `sem_branch=True` e mantém a expectativa original (diff literal, "desatualizado"); o caso com `branch:` único ganhou teste próprio (`test_head_solto_com_a_branch_dos_pareceres_simula_a_base_como_o_pr`), em que `pr` e `delta` concordam. Vermelho: `bin/forge-testes --vermelho b171fa4e --modulos test_pr_pareceres_da_branch,test_meta85_revalida` · `contagem: não prova (passa na base)=15; prova (API ausente)=2; prova (asserção)=1` (o teste novo do revalida falha na base por asserção; o do nome inválido e o do `branch_dos_pareceres` por API ausente). `python3 -m unittest tests.test_meta85_revalida tests.test_pr_pareceres_da_branch tests.test_testes_tocados` · 220 testes OK (1 pulado do sandbox, `/proc`). Nada afrouxou: a regra do parecer sem `branch:` e a do HEAD solto sem diff de parecer seguem iguais; o ramo novo só atua com `branch:` único e válido.
- A2: `test_pr_pareceres_da_branch` está no mapa `FORGE_CHECK` (bin/forge-testes:167); `tests.test_testes_tocados.MapaDoForgeCheck` verde.
- `branch_de_trabalho_valida`: `test_branch_de_nome_invalido_fica_com_a_regra_de_hoje` cobre `--repo=x/y`, `-x`, `origin/…`, `refs/heads/…`, `melhoria/a..b` (check-ref-format) e `develop` (base do fluxo), todos None; o M25 e os demais mutantes da guarda morrem.
- Mutantes: `bin/forge-mutante --base b171fa4e2e66 --processos 3` nas 4 specs (`v048-pr-pareceres-da-branch.json`, `-2`, `-3`, `-4`), `rev=501d68aa9646`: M1 a M25 `morreu`, nenhum sobrevivente, nenhum `(erro)`; M5 (1744) e M12 (1749) morrem por asserção (A3 resolvido). `--cobertura --base b171fa4e`: 1729, 1732, 1734, 1759, 1762, 1876, 1886 `coberta`; 1744 `isenta` com motivo (troca equivalente, confirmada: o M5 afirma o None); a linha 4223 do `parecer_delta` é a do M23, que morreu.
- for-each-ref único: `branches_de_trabalho` serve `branch_do_sha` e `branch_do_pr`; `branch_do_pr` (ref nomeia, uma no sha, duas no sha e git que falha: None) afirmado em `test_duas_branches_no_sha_...`; a linha morta (a recomputação em `pr_da_cli`) saiu sem ficar sem cobertura (`isenta · 1661(base)` com motivo, M2 e M56 cobrem).
- A4: o texto do PR diz 7 testes (`grep -c '    def test_'` = 7) e separa 4 por API ausente e 2 por asserção na 1ª rodada, mais o sétimo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Revalida do delta usa a mesma branch do `pr` | `test_head_solto_com_a_branch_dos_pareceres_simula_a_base_como_o_pr` | HEAD solto com `branch:` único | passou |
| Regra antiga sem `branch:` segue | `test_fora_da_branch_de_trabalho_revalida_pelo_diff_literal` | parecer sem `branch:` | passou |
| Mapa FORGE_CHECK completo | `MapaDoForgeCheck.test_mapa_lista_todo_modulo_que_usa_o_forge_check` | módulo novo | passou |
| `branch:` inválido não escolhe | `test_branch_de_nome_invalido_fica_com_a_regra_de_hoje` | hífen, `origin/`, `refs/`, `..`, base do fluxo | passou |
| Leitura única das branches de trabalho | `test_duas_branches_no_sha_...`, `test_branch_dos_pareceres_do_diff` | duas no sha, sem sha | passou |

## Volta E14.136 (delta d130edf5..14d80c85, E14.149)
O merge da develop mantém as duas entradas no mapa FORGE_CHECK (bin/forge-testes:167: test_hooks_desarma_auto e test_pr_pareceres_da_branch) e o A6 está resolvido: branch_de_trabalho_valida recusa HEAD (bin/forge-check:1759). Nada afrouxou.

- ci: 14d80c85205c4154f8ee1cd8ff99a8bc43c1d5d7 verde

### Provas (volta)
- CI do head: gh pr checks, suíte 1/5 a 5/5, bateria (passos), (python 3.14), (verificações longas), (espera parecer), (pareceres), instalação, teto de pulados e árvore já provada verdes; os dois checks de catraca falham por R-CONFORMIDADE (mudança em bin/forge-check pede o rótulo afrouxa-regra do dono), fora da conta do QA.
- Vermelho: `bin/forge-testes --vermelho d130edf5 --modulos test_pr_pareceres_da_branch` · `vermelho: base=d130edf57347 head=14d80c85205c`; test_branch_de_nome_invalido_fica_com_a_regra_de_hoje · H=ok · B=falha · prova (asserção); `contagem: não prova (passa na base)=6; prova (asserção)=1`.
- Mutante: `bin/forge-mutante tests/mutantes/v048-pr-pareceres-da-branch-4.json --base 501d68aa964687611cf48d567a276e9b22224f9d` · `rev=14d80c85205c`: M25 morreu (bin/forge-check:1734), M26 morreu (bin/forge-check:1759).
- Afetados: `python3 -m unittest tests.test_pr_pareceres_da_branch tests.test_hooks_desarma_auto` · 9 testes OK.
- Delta de QA (forge-check parecer delta): bin/forge-check, bin/forge-testes, a spec -4 e o teste, todos lidos.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| HEAD não vale como branch: | test_branch_de_nome_invalido_fica_com_a_regra_de_hoje | nome HEAD | passou (vermelho na base) |
| Mapa mantém as duas entradas | grep em bin/forge-testes:167 | conflito do merge | passou |
