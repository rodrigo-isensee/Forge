---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-git-sem-filtros-neutro
commit: abe8a4020ce09fbd98039b67eda1dbdf0c242806
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 git-sem-filtros-neutro (PR 1292, E1.801)

- ci: abe8a4020ce09fbd98039b67eda1dbdf0c242806 verde

CI do PR 1292 no head (`gh pr view 1292` dá headRefOid igual ao commit acima): `gh pr checks` com tudo `pass` (bateria em passos, pareceres, python 3.14, verificações longas, suíte partes 1 a 10, teto de pulados, instalação, catraca de conferência); só `pending` `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo do dono, e `skipping` as tarefas de push na develop.

Escopo: o `git()` do `forge-check` passa o `--no-textconv` depois de `diff`, `log` e `show` e zera o `diff.*.textconv` da config pela lista de filtros; o `git_lido` do `forge_pareceres` zera filtros clean e textconv da cópia por nome (`--config-env` vazio) e dá `(128, "")` se a leitura dos filtros falhar; spec de mutantes nova e duas specs de outros pedidos realinhadas.

## Vermelho antes do verde
`bin/forge-testes --vermelho 5cfc55f1ff4ffb2b6fd90d6ab03cb86893f92647 --modulos test_git_neutro,test_forge_pareceres,test_fechar_corte` abriu com `vermelho: base=5cfc55f1ff4f head=abe8a4020ce0`; os dois testes novos de `test_git_neutro` saem `prova (API ausente)` (o apoio `tests/apoio_git_armadilha.py` volta à base e não existe lá), o resto `não prova (herdada da base)` pela mesma falta do apoio. Para provar a falha pelo comportamento, copiei o head para o temporário e voltei só `bin/forge-check` e `bin/forge_pareceres.py` à base: `python3 -m unittest tests.test_git_neutro.TextconvECleanDaCopia tests.test_forge_pareceres.GitLidoSemFiltros tests.test_fechar_corte` deu `FAILED (failures=14)` em 39 testes: 14 subtestes caem (7 de `TextconvECleanDaCopia` e 7 de `GitLidoSemFiltros`, entre eles o ramo de falha da leitura dos filtros); `test_fechar_corte` passa na base e no head (só realinha o git falso). No head, os 5 testes novos passam (`Ran 5 tests, OK`).

## Mutantes
`bin/forge-mutante tests/mutantes/v049-git-sem-filtros-neutro.json tests/mutantes/v049-git-lido-config-neutra.json` (`rev=abe8a4020ce0`): os seis mutantes novos morrem (guarda do `--no-textconv` em `bin/forge-check:656`, textconv na lista de filtros em `:609`, falha da leitura em `bin/forge_pareceres.py:342`, textconv e clean na lista em `:25`, nome vazio do `-z` em `:344`) e os quatro da spec realinhada seguem morrendo (`:339`, `:339`, `:326`, `:339`). `bin/forge-mutante tests/mutantes/v0481-f1p2-c2b-4.json` (pedido v0481): os quatro morrem, inclusive o realinhado do `git_lido` (`:345`). `--cobertura --base 5cfc55f1`: as três linhas de guarda mudadas (`bin/forge-check:656`, `bin/forge_pareceres.py:342` e `:344`) saem `coberta`; as specs editadas aparecem só como `spec editada`.

## Critério → teste → resultado
| Critério (E1.801) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `git()` não roda textconv nem clean e a leitura segue certa (`diff`, `show`, `log -p`, `status`) | `TextconvECleanDaCopia.test_textconv_e_clean_nao_rodam_e_a_leitura_segue_certa` | atributos em `.gitattributes` e em `.git/info/attributes`; subcomando de leitura que não lê a config | passou (cai na base) |
| Opção global antes do subcomando: o textconv zerado falha fechado | `TextconvECleanDaCopia.test_textconv_com_opcao_antes_do_subcomando_falha_fechado` | `--literal-pathspecs diff` (sem `--no-textconv`) | passou (cai na base) |
| `git_lido` não roda o clean e a leitura segue certa | `GitLidoSemFiltros.test_clean_nao_roda_e_a_leitura_segue_certa` | os dois locais de atributos; nome vazio do fim da saída `-z` | passou (cai na base) |
| `git_lido` não roda o textconv e falha fechado | `GitLidoSemFiltros.test_textconv_nao_roda_e_falha_fechado` | `diff` e `show`, os dois locais | passou (cai na base) |
| Leitura dos filtros falha: o comando não roda, `(128, "")` | `GitLidoSemFiltros.test_leitura_dos_filtros_falha_e_o_comando_nao_roda` | código 2 do `config` fora de "nenhuma chave" | passou (cai na base) |
| Git falso do corte aceita o `--no-textconv` depois do `diff` | `test_fechar_corte` (suíte do módulo) | contador de `diff` do corte | passou (verde no CI) |

## Cenários e resultado real
Caminho feliz, bordas (atributos nos dois locais, subcomando que não lê a config, opção global antes do subcomando, falha da leitura dos filtros) e falha fechada cobertos acima. Sem E2E, tela nem permissão neste pedido (ferramenta de linha de comando); acessibilidade não se aplica. Suíte inteira: lida do CI do head, não rerrodada.
