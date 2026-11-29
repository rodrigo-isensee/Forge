---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-conformidade-leitura-variavel
commit: 9890a396870f23a79e91978267713a38d5e3f0cf
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.564, PR #1036, 1.ª rodada no head 9890a396)

Item revisado: E14.511 (HOOK-LEITURA-COM-VARIAVEL). `leitura_com_variavel` em `hooks/conformidade.py` libera a linha crítica que só lê, com `$?`, `$NOME` ou `${NOME}` fora de opção e saída só para /dev/null; a escrita segue recusada.

## Achados
- A1 (bloqueante) hooks/conformidade.py:1059 · `VARIAVEL_LIDA` aceita `$_`, o último argumento do comando anterior da linha: `cat -- --output=.claude/settings.json 2>/dev/null; git diff $_` passa a prova e o hook libera a escrita no caminho protegido, que a develop recusa (S1, S3). Tire `$_` e `${_}` da forma lida.

## Sondas
- S1 · conformidade, forge:tech-lead, `cat -- --output=.claude/settings.json 2>/dev/null; git diff $_` · espera: código 2 (como na develop ec7f8cf3) · obtido: código 0 no head 9890a396
- S2 · conformidade, forge:tech-lead, `cat -- --pre=sh 2>/dev/null; rg x .claude/settings.json $_` · espera: código 2 (como na develop ec7f8cf3) · obtido: código 0 no head 9890a396
- S3 · bash de um arquivo com `cat -- --output=alvo.txt 2>/dev/null; git diff $_`, alvo.txt com 9 bytes · espera: alvo.txt intacto · obtido: alvo.txt com 0 bytes (o git diff gravou no caminho escondido no `$_`)

## Verificações
- ci: 9890a396870f23a79e91978267713a38d5e3f0cf verde
- CI: `gh pr checks 1036` com rc=0 no head 9890a396 (suíte 1/5 a 5/5, instalação, passos, verificações longas, teto de pulados e catraca verdes). Suíte inteira não rerrodada.
- Testes novos, à mão: `test_leitura_com_variavel_recusa_o_que_nao_prova_leitura` e `test_fixtures_da_leitura_com_variavel` OK.
- Mutantes declarados (`tests/mutantes/v048-conformidade-leitura-variavel{,-2}.json`, 1 processo): M1 a M10 morreram, um por guarda nova (linhas 1068 a 1088 e 2377).
- S1 e S2: fixtures temporárias no lote do item, rodadas no head (código 0) e com o `hooks/conformidade.py` da develop ec7f8cf3 (código 2, recusa); apagadas depois, fora do commit. S3: bash numa pasta descartável.
- Sondas que seguem recusadas no head pelas outras regras: `sed -n 1p -i .claude/settings.json $T` e `sed -n 1p -e 'w .claude/settings.json' src/app.js $T` (código 2).

## Leitura (checklist)
- Escopo: um comportamento, 38 linhas de código no hook, dentro do teto H1; changelog, fixtures, teste e prova de custo acompanham.
- A prova só roda quando a construção recusada é variável (`achado[0] == "$"`) e depois de `construcao_nao_modelada`, sem tirar as regras de escrita, R-MAIN e R-VERIFY, que rodam igual (as sondas de `sed -i` e `w` seguem recusadas por elas).
- Defeito: a premissa "a variável vem do ambiente, a linha não a controla" vale para `$TMPDIR` e `$?`, pois atribuição, `read` e `for` recusam, mas não vale para `$_`, que a própria linha preenche com o último argumento do comando anterior. Com ele, a opção que grava (`git diff --output=`, `rg --pre=`) fica fora do alcance de `opcoes_sem_exec` e da regra de escrita, que lê só o texto (A1). Os outros especiais com nome em `\w` (`$0`-`$9`, `$PWD`, `$RANDOM`, `$LINENO`) não são preenchidos pela linha nessas formas.
- Troca da fixture e350 (`grep` por `wc -l`): mantém o que ela protegia, a mensagem da forma aceita do E3.50 numa linha fora da leitura provada.
- Recalibração do corpus: +5296 passos, total 0,497% sobre 5897219, abaixo de 0,5%, com a prova em `tests/provas/v0479-corpus-custo.md`; dentro da margem do time. O CI verde confirma a nova medida.
- Commit único, Conventional Commits em português, com a etapa.

## Parecer
Reprovado. O desenho é bom e os testes cobrem cada guarda, mas o hook protegido passa a liberar uma escrita em caminho protegido que a develop recusa (A1, S1 e S3): o `$_` carrega para o comando de leitura um valor escrito pela própria linha. Ajuste sugerido: tirar `_` de `VARIAVEL_LIDA` (por exemplo, `\$(?:\?|(?!_\b)\w+|\{(?!_\})\w+\})`, ou recusar `$_` e `${_}` antes da prova), uma fixture `-bloqueia` com a S1, um caso em `test_leitura_com_variavel_recusa_o_que_nao_prova_leitura` e o mutante dessa guarda. A medida do corpus pode mudar alguns passos; a margem até 0,5% é de 179.
