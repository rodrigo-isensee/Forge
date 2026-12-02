---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-hookspath-so-leitura
commit: 84af23983e2d924af112514208cf8e968121cd09
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 hookspath só leitura (E14.1320, PR 1129, volta 2)

- ci: 84af23983e2d924af112514208cf8e968121cd09 verde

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

## Revalidação da volta 2 (head 84af23983e2d, delta d40d89d..84af239)
- A1 (M8) resolvido: M8 declarado; morre.
- Testes: `python3 -m unittest tests.test_hookspath_so_leitura` · Ran 11 tests · OK.
- Vermelho (`bin/forge-testes --vermelho d40d89d283c4 --modulos test_hookspath_so_leitura`): `vermelho: base=d40d89d283c4 head=84af23983e2d`; provam (asserção, H=ok B=falha): `test_acao_depois_de_posicional_nao_conta_como_leitura` e `test_leitura_passa` (caso `--get -- core.hooksPath`); `contagem: não prova (passa na base)=9; prova (asserção)=2`. `test_git_grava_com_a_acao_depois_de_posicional` passa na base por desenho (documenta o git real, S5).
- Mutantes (`bin/forge-mutante tests/mutantes/v048-hookspath-so-leitura.json --base d40d89d283c4`): M1 a M11 morreram (M8 1600, M9 1608, M10 1602, M11 1602). Nenhum sobrevivente. Cobertura (`--cobertura --base d40d89d283c4`): linhas 1602 e 1608 cobertas; nada sem mutante.
- Sondagem direta de `config_so_le`: `core.hooksPath x --get`, `--get core.hooksPath --unset`, `--get -- -x`, `--get core.hooksPath -l` recusam; `--get core.hooksPath`, `--get -- core.hooksPath`, `--list`, `-l` passam. Lado conservador: `--get core.hooksPath --` e `--get --default x k` (valor de `--default` parece posicional) recusam, falso positivo sem risco.
- CI: `gh pr checks 1129` no head 84af23983e2d: todos os concluídos verdes (suíte 1 a 10, bateria pareceres/passos/espera parecer, catraca, instalação, teto de pulados); nenhum falho.
