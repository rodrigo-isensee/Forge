---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.48.8
branch: melhoria/v049-marca-0488
commit: 8439c9a53488bdf70fb869fc240da66179146822
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: release-0.48.8 (E2.8, revalidação da marca no PR 1173 e da leva inteira contra a main)

Esta é a 2.ª rodada. A 1.ª (E2.4, `commit: deb70e04`, aprovada e sem achados) fica no git, no commit `c38078cc`, e não é recopiada aqui. Ela ficou desatualizada porque a develop `829e6f41` entrou na marca (`e397f417`) e trouxe 4 PRs novos (#1168, #1171, #1172 e #1174). Depois disso, o `8439c9a5` anexou os fragmentos deles ao `[0.48.8]` do `CHANGELOG.md`. A leva agora é `origin/main..8439c9a5`: 25 PRs e 224 arquivos. A `origin/main` continua em `21ccd90d`. Quem revisa é o security-engineer, que não é o autor. A revisão foi feita numa cópia própria, `wt/v049-marca-0488-security-engineer-3` (`forge-copia clone --revisao`).

- ci: 8439c9a53488bdf70fb869fc240da66179146822 verde

Gatilhos: workflows do próprio Forge (`catraca.yml`, `ci.yml`, `espera.yml`), controles do Forge (`hooks/conformidade.py`, `hooks/agentes.py`, `hooks/pesado.py`, `hooks/hooks.json`, `bin/forge-check`, `bin/forge_autorizacao.py`, `bin/forge-fechar`, `bin/forge-copia`) e testes de controle com valor esperado trocado.

## Delta lido (`deb70e04..8439c9a5`)
- **`forge-check parecer delta`:** sem o que veio da base, o domínio não mudou, porque só o `CHANGELOG.md` mudou. Como este parecer cobre a leva contra a main, li também o que a develop trouxe: `bin/forge-copia`, `hooks/conformidade.py`, `stacks/*/pronto.md`, testes e mutantes (19 arquivos, +572 e -38 linhas).
- **Cobertura dos 4 PRs novos:** cada um tem parecer de segurança `aprovado` com `branch:` igual à dele: `v049-copia-caminho-real` (`25b2518a`), `v049-historico-brief-removido` (`5613cd81`), `v049-quotepath-node-react` (`53755760`) e `v049-quotepath-python` (`4383d34a`). Para cada merge de primeiro pai (`e89da3bc`, `7ce3c8b7`, `a9fa23d7` e `829e6f41`), a árvore do merge, fora de `docs/{reviews,qa,security,devops}/`, é igual ao `git merge-tree` entre o `commit:` do parecer e a develop de antes. Nos 4 casos a diferença tem 0 arquivos. Ou seja, nenhum código entrou depois do parecer.
- **`hooks/conformidade.py` (#1171, com o rótulo):** a mudança aperta o controle. `acrescenta_linha_de_portao` e `remove_linha_protegida` passam a ler o alvo por `realpath_pela_pasta` (`hooks/conformidade.py:1700` e `:1754`), e não mais por `normpath` ou pelo texto cru. Com isso, um link de arquivo ou de pasta, `./`, `../` ou barra dupla não tira mais o pedido do regex `docs/pedidos/*.md`. Isso fecha o desvio por link que a A1 da segurança do PR 1171 apontou.
- **`bin/forge-copia` (#1168, fora da lista da catraca):**
  - **Clone pelo caminho pedido** (`bin/forge-copia:430`). `destino_dentro` (`:123`) continua barrando `..` e conferindo o caminho real dentro da pasta liberada. Sem `..`, o caminho pedido e o real apontam para o mesmo objeto, porque o kernel resolve os links do mesmo jeito. A troca não abre escrita fora da pasta.
  - **`limpar` do clone em `--detach`.** Esta é a mudança que afrouxa: antes, a cópia fora de uma branch sempre ficava. Agora o clone do fechamento é apagado, mas só quando todas as condições abaixo valem:
    - é clone, não worktree;
    - tem o mesmo origin da pasta de onde o comando roda, comparado pela URL normalizada;
    - não tem branch local além da padrão;
    - o HEAD está contido na base;
    - passa pela conferência de sujeira (`fora_do_fechamento`, `:323`).
  - **Conferência de sujeira** (`sujeira`, `:296`). Ela fica mais estrita para todo clone: `status --ignored` e `rev-list --all --reflog`. O PR mesclado não vale para o clone em `--detach`. Os testes `test_clone_em_detach_com_commit_so_no_reflog_fica*`, `test_clone_com_arquivo_ignorado_fica`, `test_clone_de_item_em_detach_com_pr_aberto_fica`, `test_clone_em_detach_de_outro_repositorio_fica` e `test_worktree_em_detach_fica` cobrem a perda de trabalho local. O alvo continua preso à pasta liberada (`:344`).
  - **Teste com valor esperado trocado.** `Limpar.test_head_solto_fica` mudou de expectativa, de acordo com a regra nova: o HEAD fora da base fica. Isso está analisado no parecer do #1168.
- **`stacks/*/pronto.md` (#1172 e #1174):** só acrescentam `-c core.quotePath=false` ao `git diff` do pronto rápido. A lista continua com `--line-prefix=./`, então um nome que começa com `-` não vira opção. Um nome com aspa, barra invertida ou quebra de linha continua saindo entre aspas, e a ferramenta barra (falha fechada).
- **Catraca contra a main, sem rótulo** (`tests/catraca.py --modo regras --base origin/main --head 8439c9a5`, eventos vazios): pede o rótulo do dono para os mesmos 6 arquivos da 1.ª rodada (`catraca.yml`, `ci.yml`, `espera.yml`, `bin/forge-check`, `bin/forge_autorizacao.py`, `hooks/conformidade.py`). Os testes de valor esperado trocado passam de 7 para 8, porque entrou o `test_head_solto_fica` acima. Nenhum teste foi apagado.
- **Segredo e texto oculto:** nas 572 linhas acrescentadas do delta, e nas 6998 linhas da leva inteira fora dos pareceres, a busca por padrões de segredo encontrou 0 ocorrências. Também não há caractere de controle, bidirecional ou de largura zero. Nas linhas novas de `bin/`, `hooks/` e `scripts/` não há `shell=True`, `os.system`, `eval`, `exec` nem acesso à rede.

## Para o PR `homolog` → `main`
A orientação da 1.ª rodada continua valendo, com uma mudança: a tabela das regras afrouxadas passa a citar 15 PRs rotulados, porque o #1171 entrou. São eles: #1148, #1150, #1152, #1153, #1155, #1156, #1158, #1160, #1161, #1164, #1166, #1167, #1169, #1170 e #1171. Cada um vai numa linha `- #<n> · motivo: <motivo> · pedido: <pedido>`. Os PRs #1168, #1172 e #1174 estão sem rótulo e não tocam arquivo da lista da catraca. O PR da main continua precisando do rótulo `afrouxa-regra` do dono, aplicado depois do último push (R-CONFORMIDADE).

## Riscos aceitos e ferramentas
Nenhum risco aceito. A 1.ª rodada não teve achados, e esta também não tem. As ferramentas usadas foram git (`merge-tree` e árvores), `gh`, `tests/catraca.py` em simulação e leitura estática. Não rodei a suíte, que vale pelo CI do Revisar-sha: o run 47283552376 (CI) deu `success` no `8439c9a5`, e a Catraca 47283622557 também deu `success` no mesmo sha. `gitleaks`, `osv-scanner`, `semgrep`, `zizmor`, `actionlint` e `trivy` não estão no PATH, e isso fica registrado como lacuna. A busca de segredo foi feita por padrões.
