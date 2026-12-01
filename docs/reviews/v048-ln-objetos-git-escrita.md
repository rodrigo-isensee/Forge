---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ln-objetos-git-escrita
commit: 80a81f6f2482b7465cad38fb46b26dfee6e5aa24
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (PR 1124, E14.1217, 1ª rodada)

Diff lido: `e0e251db..80a81f6f` contra a develop (`hooks/conformidade.py`, `tests/test_doutor_objetos_vazios.py`, as specs `v048-ln-objetos-git-escrita.json` e `v0451-n1n3.json`, o fragmento do changelog).

- ci: 80a81f6f2482b7465cad38fb46b26dfee6e5aa24 verde

CI do `Revisar-sha` lido por `gh run view` (run 46756688457): suíte 1-10/10, bateria (passos, python 3.14, verificações longas, espera parecer, pareceres), instalação, teto de pulados e árvore já provada em `success`; Catraca, Espera e Obsoletas do mesmo SHA em `success`. O `gh pr checks 1124` já mostra o head `a6f258f8` (parecer do QA, só `docs/qa/`), com os checks ainda sem relato. Não rerrodei a suíte.

À mão: `python3 -m unittest tests.test_doutor_objetos_vazios` (18 testes, OK); `bin/forge-mutante tests/mutantes/v048-ln-objetos-git-escrita.json`: M1 a M4 mortos; `bin/forge-mutante tests/mutantes/v0451-n1n3.json --ids L1,L2,L3`: mortos; `bin/forge-mutante --cobertura --base e0e251db`: a linha de guarda `hooks/conformidade.py:2747` coberta por L1-L3 e M4.

## O que conferi
- **Decisão contra o A1 do #1108 (paridade com a base).** Registrada no PR, em "Decisão técnica", com o motivo: a paridade servia à leitura e o link físico não é leitura (mesmo inode, grava no objeto), o que o A2 da segurança no #1108 reproduziu trocando um blob. A saída para quem só lê fica (`cp` sem `-l`/`-s`, `install`, `cat`), e o teste de controle a fixa. Aceito: aperta a regra, não afrouxa, e a tupla `generico` com um item só deixa as regras específicas barrando como antes.
- **Teste invertido (`tests/test_doutor_objetos_vazios.py:74`).** O `test_ln_lendo_objeto_pelo_rev_parse_segue_livre` virou `test_link_para_objeto_pelo_rev_parse_recusa`, com as duas origens antigas (objeto e `c*`) e mais `--git-common-dir`, `--absolute-git-dir`, crase, variável e curingas, para `ln`, `ln -s|-f|-sf|-P`, `cp -l|-s`. O teste de ausência antigo deixou de existir, então nada procura texto que sumiu (item 11).
- **Spec `v0451-n1n3.json`.** O `de` de L1, L2 e L3 bate com a linha 2747 atual, e o `para` de L1 e L3 manteve a troca original (tirar o ramo do `cp` com link; tirar o filtro de opção do `cp`). Os três morrem.
- **Guardas do diff.** Quatro linhas mudadas (133, 138, 2180, 2747), um mutante por linha, cada um com teste de comportamento do ramo de recusa.
- **`ESCRITA_NO_TEXTO`.** `\blink(Sync)?\(` e `link_to\(` não casam `islink(` nem `readlink(`; o `checar_texto` só recusa com caminho protegido literal no texto. Sonda: `os.path.islink('.git/objects/...')` e `os.readlink('.git/HEAD')` num `python3 -c` seguem livres (rc 0); `node -e "fs.linkSync('.git/objects/...')"` recusa.
- **Bordas sondadas no hook do head** (rc 2): `link --` e `ln --` com origem pelo `rev-parse`, `--git-path objects`, `..././objects/...`, `.../../.git/objects/...`.
- Tamanho: 6 linhas de código, um comportamento. Commit único, Conventional Commits, fragmento em `changelog.d/`.

## Achados
- A1 (recomendado) hooks/conformidade.py:2180 · O link físico pelo `git rev-parse` para HEAD e refs segue livre (sonda rc 0: `ln "$(git rev-parse --git-dir)"/HEAD h`, idem `refs/heads/develop`); o motivo do PR (o link físico não é leitura) vale ali também. Igual na base; cartão para a segurança decidir.
