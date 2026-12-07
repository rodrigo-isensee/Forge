---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-git-sem-filtros-neutro
commit: abe8a4020ce09fbd98039b67eda1dbdf0c242806
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (E1.817, PR 1292, E1.801)

Gatilhos: hook fora do sandbox, execução de programa vindo da config da cópia (cartão GIT-LIDO-HERDA-CONFIG-DO-USUARIO).

Lido: o delta `5cfc55f1..abe8a402` (`bin/forge-check`, `bin/forge_pareceres.py`, `tests/apoio_git_armadilha.py`, `tests/test_git_neutro.py`, `tests/test_forge_pareceres.py`, `tests/test_fechar_corte.py`, mutantes e fragmento do changelog).

Conferido no head:
- `git()` (`bin/forge-check:609`, `:612`, `:656`): o `diff.<x>.textconv` entra na leitura da config e é zerado (vazio: erro, não programa; falha fechada); `diff`, `log` e `show` no 1.º argumento ganham `--no-textconv`, o que cobre `show` e `log`, que pulam a leitura da config (`GIT_SEM_FILTRO`). Opção global antes do subcomando: lê a config e zera (teste `test_textconv_com_opcao_antes_do_subcomando_falha_fechado`).
- `git_lido` (`bin/forge_pareceres.py:25`, `:340-344`): lê os nomes de filtro e `textconv` só com a config da cópia (global e sistema fora) e os zera por `--config-env`; leitura que sai acima de 1 devolve (128, "") sem rodar o comando (teste `test_leitura_dos_filtros_falha_e_o_comando_nao_roda`).
- Atributo na árvore e em `info/attributes`: os dois cobertos pela armadilha (`tests/apoio_git_armadilha.py`).
- Rodei os testes novos de abuso e os vizinhos: `TextconvECleanDaCopia`, `GitLidoSemFiltros`, `test_fechar_corte` (39 testes, OK). Suíte inteira: CI do PR 1292 no head abe8a402, todos os jobs de suíte, bateria, instalação e catraca verdes; pendentes só os portões que esperam este parecer e o rótulo do dono.

## Achados
- A1 (recomendado) bin/forge-check:656 · não explorável: todo `diff` com patch que passa pelo `git()` já leva `--no-ext-diff` e o `git_lido` não roda `diff`; mas `diff.external` e `diff.<x>.command` da cópia rodam num `diff` sem ele (S1, S2). Pôr `--no-ext-diff` junto do `--no-textconv` no `diff`.
- A2 (recomendado) bin/forge-check:620 · não explorável: nenhum chamador roda `ls-files -m`; com ele, o `ls-files` (em `GIT_SEM_FILTRO`, sem leitura da config) roda o `filter.<x>.clean` da cópia num arquivo de mtime mudado (S3). Tirar `ls-files` da lista quando houver `-m`/`-d`, ou cartão.

## Sondas

## Detalhe dos achados
Sondas executadas (script local em scratchpad, repositório descartável com o programa do atacante que cria uma marca):
- S1: `git()` com `diff.external` na config local, `git(rep, "diff")` · espera: sem marca · obtido: rc=128, marca `ext` criada. Com `--name-only`, `log -p` e `show`: sem marca. `git_lido(rep, "diff")`: marca criada.
- S2: `diff.x.command` + `.gitattributes` `f diff=x`, `git(rep, "diff")` · espera: sem marca · obtido: marca `cmd`; com `--no-ext-diff`: rc=0, sem marca.
- S3: `filter.y.clean` + atributo, mtime do arquivo mudado com o mesmo tamanho, `git(rep, "ls-files", "-m")` · espera: sem marca · obtido: marca `clean`; controle `status --porcelain`: sem marca (zerado).
- S4: submódulo com `filter.y.clean` na config dele (`.git/modules/sub/config`) e atributo nele: `git(rep, "status", "--porcelain")`, `git(rep, "diff", "--name-only")` e `git_lido(rep, "status", "--porcelain")` · espera: sem marca · obtido: marca `clean` nos três.

A1 e A2: severidade baixa (caminho latente, sem chamador hoje; vira média no 1.º chamador novo). Correção mínima de A1: no `git()`, inserir `--no-ext-diff` depois de `diff` (o `log` e o `show` não rodam diff externo sem `--ext-diff`, S1); no `git_lido`, o mesmo se algum dia ele rodar `diff`. A2: tirar `ls-files` de `GIT_SEM_FILTRO` ou zerar quando o comando tem `-m`, `--modified`, `-d` ou `--deleted`. Esforço P. Dono: autor de E1.801.

Cartão (fora do delta, G1.2): SUBMODULO-CONFIG-NAO-ZERADA. O `git()` e o `git_lido` leem os nomes de filtro só na config do repositório de cima; o `status` e o `diff` contra a árvore descem ao submódulo, que roda o `git` filho com a config própria dele (S4). Para o `git()`, o caminho é anterior a este PR (o `clean` já era zerado só na config de cima); para o `git_lido`, os chamadores de hoje (`remote get-url`, `cat-file`, `ls-remote`, `fetch`) não leem a árvore. Alcance a confirmar: hook fora do sandbox que roda `status` sobre pasta onde o agente cria submódulo (ex.: `hooks/vigia.py:489`, com pathspec dos caminhos protegidos). Correção proposta: `--ignore-submodules=all` em `status` e `diff` de árvore no `git()` e no `git_lido`, ou `-c submodule.recurse=false` mais `diff.ignoreSubmodules=all` no `GIT_NEUTRO`. Dono: `software-architect` (desenho) e autor do `git()`. Sem `explorável:`: não provei um hook atual que alcance o submódulo.

Cartão (fora do delta, anterior a E1.801): o `git_lido` roda `ls-remote` e `fetch` com a config local da cópia; `core.sshCommand`, `credential.helper`, `remote.<n>.uploadpack` e `url.<x>.insteadOf` locais não são zerados (o `ext::` sim). Fica para o modelo de ameaças do cartão GIT-LIDO-HERDA-CONFIG-DO-USUARIO; não sondado nesta rodada.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, as sondas acima e os testes novos de abuso, locais. Sem varredura de segredo nem de dependências: o delta não toca dependência nem configuração de credencial.
