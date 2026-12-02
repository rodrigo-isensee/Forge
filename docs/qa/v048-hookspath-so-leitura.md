---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-hookspath-so-leitura
commit: d40d89d283c4e55346a639de425fbf1802457ca8
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 hookspath só leitura (E14.1303, PR 1129, volta 1)

- ci: d40d89d283c4e55346a639de425fbf1802457ca8 verde

## Achados
- A1 (bloqueante) hooks/conformidade.py:1599 · `if nome_do_arquivo:` (guarda nova que pula o valor de -f/--file) sem mutante declarado; a cobertura aponta `sem mutante`. Declarar M8 (`if nome_do_arquivo:` para `if False:`); rodei e morre, falta só a spec do autor.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Abuso `--global` | `test_escrita_global_recusa` | escrita global do caminho dos hooks | passou |
| Abuso `--file`, `-f`, `--file=` | `test_escrita_por_arquivo_recusa` | escrita por arquivo | passou |
| Abuso `-c`, também antes de `config --get` | `test_escrita_por_c_recusa_tambem_antes_de_uma_leitura` | `-c` não vira leitura | passou |
| Abuso `--unset`, `unset`, `--unset-a`, `-le` e misturas com `--get`, `--list`, `--add` | `test_unset_recusa_tambem_junto_de_uma_leitura` | ação a mais junto da leitura | passou |
| Abuso edição `-e` com `--get` | `test_edicao_curta_recusa_junto_de_uma_leitura` | opção curta | passou |
| A1 da volta 1: `-f`/`--file` seguido de `--get`, `-l`, `--list`, `--get-regexp` grava no arquivo | `test_valor_de_f_e_file_nao_conta_como_leitura` | valor de -f/--file não é a ação | passou |
| Nome da ação como arquivo não troca a chave do repositório | teste do atalho `--get` (nome começa com `test_link_`) | arquivo com nome de ação | passou |
| Git real (S3) grava no arquivo de nome `--get` e o inclui | `test_git_grava_no_arquivo_com_o_nome_da_acao_e_o_inclui` | comportamento real do git | passou |
| Controles de leitura e de ativação (`core.hooksPath .githooks`) | `test_leitura_passa` | leitura passa; ativação mantida | passou |

## Revalidação da volta 1 (head d40d89d283c4, delta a915648..d40d89d)
- Testes: `python3 -I tests/test_hookspath_so_leitura.py` · Ran 9 tests · OK.
- Vermelho (`bin/forge-testes --vermelho a915648ea0ac --modulos test_hookspath_so_leitura`): `vermelho: base=a915648ea0ac head=d40d89d283c4`; provam (asserção, H=ok B=falha): `test_valor_de_f_e_file_nao_conta_como_leitura`, o teste do atalho `--get` e `test_git_grava_no_arquivo_com_o_nome_da_acao_e_o_inclui`; os outros 6 passam na base (esperado, guardam o que já existia). `contagem: não prova (passa na base)=6; prova (asserção)=3`.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-hookspath-so-leitura.json`, rev=d40d89d283c4): M1 morreu (3155), M2 morreu (1604), M3 morreu (1605), M4 morreu (3153), M5 morreu (1602), M6 morreu (1601), M7 morreu (1603). Nenhum sobrevivente.
- Cobertura (`bin/forge-mutante --cobertura --base origin/develop`): `sem mutante · hooks/conformidade.py:1599 · nome_do_arquivo` (confirma o M8 faltante; A1). Linhas 1601 a 1604, 3153 e 3155 cobertas.
- M8 de sondagem (spec minha, fora do repositório): `if nome_do_arquivo:` para `if False:` · `M8 · morreu · hooks/conformidade.py:1599`. O código está certo; falta o mutante declarado.
- CI: `gh pr checks 1129` no head d40d89d283c4: todos os checks concluídos e verdes (suíte 1 a 10, bateria pareceres, passos e espera parecer, catraca, instalação, teto de pulados); nenhum pendente.
