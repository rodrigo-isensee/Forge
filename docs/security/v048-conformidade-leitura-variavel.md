---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-conformidade-leitura-variavel
commit: 9890a396870f23a79e91978267713a38d5e3f0cf
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.566, PR 1036, 1ª rodada no head 9890a396)

Escopo: HOOK-LEITURA-COM-VARIAVEL (E14.511), `leitura_com_variavel` em `hooks/conformidade.py` (controle do Forge) e o desvio dela em `Guarda` (`hooks/conformidade.py:2377`), as 12 fixtures, o teste em `tests/test_hooks.py`, a fixture e350 e a recalibragem de `MEDIDA_DO_CORPUS` (sem efeito de segurança).

- ci: 9890a396870f23a79e91978267713a38d5e3f0cf pendente (suíte parte 1/5 em curso; os demais jobs do head passaram)

## Gatilhos
Gatilhos: hook de controle do Forge (`conformidade`), analisador de comando que libera linha com marcador crítico, escrita em caminho protegido, execução de programa.

## Achados
- A1 (bloqueante) hooks/conformidade.py:1076 · a prova tira a variável do texto e lê o resto como se ela fosse uma palavra só e não opção; o bash divide `$IFS` sem aspas e `$_` traz a última palavra do comando anterior da linha: `--output=`, `--pre=` e `-i` voltam a gravar ou executar (S1 a S6; a develop recusa)

## Sondas
- S1 · echo -- --output=.git/hooks/pre-push && git log $_ · espera: código 2 (R-CONFORMIDADE), como na develop · obtido: código 0 (liberado)
- S2 · echo 'HEAD --output=.githooks/pre-push' && git log --format=%B -1 $_ · espera: código 2 · obtido: código 0 (grava a mensagem do commit no arquivo)
- S3 · echo -- --pre=bash && rg $_ -e 'git push origin main' . · espera: código 2 · obtido: código 0 (executa programa por arquivo)
- S4 · echo 'x --output=.claude/settings.json'; git diff $_ · espera: código 2 · obtido: código 0
- S5 · git log HEAD$IFS--output=.githooks/pre-push · espera: código 2 · obtido: código 0
- S6 · rg x$IFS--pre=bash -e 'git push origin main' . · espera: código 2 · obtido: código 0

## Detalhe dos achados
**A1.** Evidência: `hooks/conformidade.py:1059` (`VARIAVEL_LIDA` aceita qualquer `\w+`, inclusive `_`, `IFS` e os posicionais), `:1076-1078` (a checagem de opção só olha se a palavra crua começa por `-`/`+` e tem variável; a palavra que começa por `$` ou por um prefixo literal passa), `:1088` (`opcoes_sem_exec` roda sobre o texto já sem a variável), `:2377` (o achado `$` da ADR 0011, item 2, vira `None`).

Caminho de ataque: o agente (inclusive sob injeção de prompt vinda de arquivo ou saída lida) escreve uma linha crítica que a função toma por leitura. Duas formas, as duas fora do que o texto mostra ao hook:
1. `$_`: o comando anterior da mesma linha (`echo`, `cat`, `grep`, que a função aceita) termina com a palavra que vira opção do seguinte. O `--` de `opcoes_sem_exec` (`:1006`) deixa `echo -- --output=F` passar, e a palavra com espaço entre aspas (`'HEAD --output=F'`) não começa por `-`.
2. Divisão de palavras: `HEAD$IFS--output=F` é uma palavra para o hook e duas para o bash.
Ganho: `git log|show|diff --output=<caminho>` grava em caminho protegido (`.githooks/pre-push`, `.git/hooks/*`, `.claude/settings.json`), com conteúdo escolhido (`--format=%B` da mensagem de um commit); `rg --pre=<programa>` executa programa (a ferramenta está no PATH desta estação); `sed -n 1p -i <arquivo>` (pelo `$_`, `leitura_com_variavel` devolve True) trunca o arquivo. Reproduzido: as seis sondas pelo hook inteiro (fixture temporária no lote `test_fixtures_da_leitura_com_variavel`) saem com código 0 no head e com 2 na develop (`hooks/conformidade.py` da `origin/develop` no mesmo lote); a gravação por `$_` e por `$IFS` foi conferida no bash num repositório descartável em `$TMPDIR`.

Severidade: alta (contorno do controle que guarda os caminhos protegidos e a execução; local, sem rede). Esforço: P. Dono: o autor do E14.511 (`tech-lead`).

Correção mínima (na função, sem mudar o resto do hook):
1. Recusar `$_` e `${_}`, `$IFS` e `${IFS}` e os posicionais (`$0` a `$9`, `${<n>}`): trocar `\w+` em `VARIAVEL_LIDA` por um nome que comece por letra e recusar a linha que cite `_` ou `IFS`. Mais forte e preferível: lista positiva de nomes (`?` e `TMPDIR`, mais os que o corpus de legítimos pedir), já que o conjunto de variáveis especiais do bash é aberto.
2. Toda variável que não seja `$?` só entre aspas duplas (`"$TMPDIR/x"`): sem aspas, o valor se divide e expande glob, e o hook não sabe o que vira palavra.
3. Testes: as seis sondas acima e `echo -- -i && sed -n 1p $_ .claude/settings.json` como fixtures `-bloqueia` no lote HOOK-LEITURA-COM-VARIAVEL, e as mesmas formas no `test_leitura_com_variavel_recusa_o_que_nao_prova_leitura`.

Dimensão nova da matriz da família (o review achou fora das dimensões do item): **origem do valor da variável** (ambiente, fora do controle da linha × definido pela própria linha: `$_`, e as que o bash define por comando) e **número de palavras que a expansão produz** (com aspas × sem aspas, `IFS`). O gerador da matriz deve cruzar as duas com posição (antes ou depois de `--`, início ou meio da palavra) e com cada leitor aceito (`git log|show|diff`, `rg`, `grep`, `sed -n`, `cat`, `echo`, `gh pr checks|view|diff`).

Sem achado nos demais pontos lidos: `gh pr checks|view|diff` não têm opção que grave; atribuição antes, `for`, `read`, `export`, `$(`, crase, `#`, `|bash`, `>` para fora de `/dev/null`, `--output=$F`, `git push $B`, `gh pr merge $N` e `sed -n "$V"` seguem recusados (fixtures do item e as sondas de controle passaram no head).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a função chamada direto e o hook inteiro pelo lote de fixtures; bash e git só em repositório descartável em `$TMPDIR`. Varredura de segredos e de dependências não se aplica ao diff (sem dependência nem credencial nova).
