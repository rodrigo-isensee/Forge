---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-conformidade-leitura-variavel
commit: 2bf5a23e1c5c5a933cc093f9f9b727509b4b040b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.602, PR 1036, volta 1 no head 2bf5a23e)

Escopo: só o delta da volta 1 (`be407ceb..2bf5a23e`, E14.581): `VARIAVEL_LIDA` com lista fechada (`$?` e `$TMPDIR`/`${TMPDIR}` no início da palavra) e a recusa de `<` e heredoc em `leitura_com_variavel` (`hooks/conformidade.py:1061`, `:1071`), as 11 fixtures novas, as 2 ajustadas e os testes em `tests/test_hooks.py`. Delta lido por `forge-check parecer delta` (no domínio: `hooks/conformidade.py` e as fixtures; fora: changelog e mutantes). A rodada anterior fica no git.

- ci: 2bf5a23e1c5c5a933cc093f9f9b727509b4b040b verde

Gatilhos: hook de controle do Forge (`conformidade`), analisador de comando que libera linha com marcador crítico, escrita em caminho protegido, execução de programa.

## Estado dos achados anteriores
- A1 (bloqueante) resolvido: `$_`, `${_}`, `$IFS`, `${IFS}`, posicionais e qualquer nome fora da lista recusam (`hooks/conformidade.py:1061`: depois do `sub` sobra `$` e a palavra recusa em `:1078`). S1 a S6 viraram fixtures `-bloqueia` (`leitura-variavel-sublinhado-*`, `leitura-variavel-ifs-*`) e saem com código 2 pelo hook inteiro; o caso `echo -- -i && sed -n 1p $_ .claude/settings.json` da correção mínima também sai com 2 (sonda pelo hook inteiro).
- A2 do QA (heredoc, entrada redirecionada, caminho sensível com variável): `cat <<$X`, `cat $F<$G` e `cat ~/.ssh/$F` saem com 2 (fixtures `leitura-variavel-heredoc-bloqueia`, `-entrada-redirecionada-bloqueia`, `-caminho-sensivel-bloqueia`; `<` em `:1071`, nome fora da lista em `:1061`).

## Conferência do delta
- Origem do valor (dimensão nova da rodada anterior): só `$?` (número, uma palavra) e `$TMPDIR` (do ambiente; a linha não atribui, atribuição recusa) entram. `$TMPDIRX`, `~/.ssh/$TMPDIR` (meio da palavra), `$$?`, `${?}`, `${TMPDIR:=...}`, `$TMPDIR$_`, `$TMPDIR$IFS--x` e `$'\x2d-pre=bash'` recusam.
- Número de palavras: `"$TMPDIR --output=F"` e `$TMPDIR\ --output=F` passam, mas são uma palavra só no bash (caminho, não opção); `x$?--output=F` vira `x0--output=F`, uma revisão. Com `$TMPDIR` vazio, o que sobra da palavra é o que `opcoes_sem_exec` confere (`$TMPDIR--pre=bash` recusa; `${TMPDIR}*` recusa pelo `*` no início).
- Redirecionamento: `>|`, `1>`, `2>$TMPDIR/x`, `0</dev/null` e `| tee` recusam; `2>/dev/null`, `&>/dev/null` e `2>&1` passam (sem escrita).
- `test_leitura_com_variavel_nao_grava_pelo_sublinhado` roda bash só na linha que a prova libera, em pasta temporária com `PATH` e `HOME` restritos: sem risco para a estação.

## Cartão (fora do delta, G1.2; recomendado, sem caminho explorável)
- `hooks/conformidade.py:1087`: o ramo `sed -n <linhas>p` (1ª rodada, E14.511) aceita `-i` porque `CURTAS_SEM_EXEC` (`:144`) tem o `i` do `grep`: `sed -n 1p -i src/app.js; echo 'git push' $?` sai com código 0 e reduz o arquivo à 1ª linha. Caminho protegido segue recusado pelas outras guardas (`.claude/settings.json` e `.githooks/pre-push` com `-i` saem com 2), e arquivo comum o agente já escreve por outros meios: sem ganho para o atacante, não bloqueia. Correção mínima: no ramo do `sed`, recusar qualquer argumento depois de `-n <linhas>p` que comece por `-` (`-i`, `--in-place`, `-s`, `-z`...), e a docstring só afirma "nenhum comando escreve" com isso. Dono: `tech-lead` (autor do E14.511).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff; a função chamada direto (44 sondas); o hook inteiro por fixtures temporárias no lote `test_fixtures_da_leitura_com_variavel` (13 sondas, apagadas depois); os 3 testes do item (`Ran 3 tests ... OK`). Varredura de segredos e de dependências não se aplica ao diff.
