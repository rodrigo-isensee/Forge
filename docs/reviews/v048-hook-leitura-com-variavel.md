---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-hook-leitura-com-variavel
commit: 91cb36195ab80d3c0894d07af489096f6ba3c4e1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048, HOOK-LEITURA-COM-VARIAVEL (E14.1371), etapa E14.1385

## Achados
- A1 (recomendado) hooks/conformidade.py:1145 · o ramo GIT_SO_LE dá `continue` antes do filtro de curinga e chave dos outros leitores: `x=a; git rev-parse {--git-path,$x}` e `git rev-parse *` passam e a chave fura a lista de opções. Nenhuma opção de rev-parse ou merge-base grava hoje; aplique o mesmo filtro.
- A2 (recomendado) hooks/conformidade.py:1109 · linha da docstring com 204 caracteres, o resto do arquivo quebra perto de 120; quebre a linha.

## Sondas

## Parecer
Aprovado no head 91cb3619. O diff faz o que o E14.1371 pede: libera a leitura com variável atribuída na própria linha (`nome=valor` entre `;`/`&&`, `for` até o `done`), o `cd` literal, o cache do gh no temporário, `gh pr list`, `gh run list|view` e `git merge-base|rev-parse` com opções de leitura, e passa a recusar `sed -n <linhas>p` seguido de opção (`-i`, `-e w`), que antes passava. A isenção continua restrita ao achado `$` da construção não modelada (`conferir_linha`); as outras checagens do hook não mudam.

Nenhuma escrita fica menos protegida. Sondei a função direto com `python3 -I` e 55 entradas: tudo que grava, roda programa ou depende de valor de fora foi recusado (`cat $x; x=a`, `x=a | cat $x`, `(x=a); cat $x`, `x=--output; cat $x`, `x=a; x=b; cat $x`, `{ x=b; }`, `IFS=. cat $x`, `cat ${x:-b}`, `for ...; done > o`, uso depois do `done`, `cd -P`, `git -C`, `git log --output=`, `git diff --ext-diff`, `gh run rerun|cancel`, `gh api -X DELETE`, `sed -n 1p $x -i`, `echo $x | sh`). A única folga achada é a A1, sem gatilho de escrita.

Práticas: nomes claros e comentários com o porquê; só a docstring longa da A2. Tamanho (H1): `hooks/conformidade.py` +66/-9, dentro do teto. Commits em Conventional Commits, um comportamento, com o fragmento `changelog.d/v048-hook-leitura-com-variavel.md`.

Verificadores, rodados por mim no diff:
- `bin/forge-mutante --cobertura --base e1d3c728`: cada guarda mudada tem mutante declarado (N1 a N23 e M8).
- `bin/forge-mutante --base e1d3c728 --processos 1`, nas duas specs do pedido e `--ids M8` na spec antiga: os 24 mutantes morreram. O N19 morre por erro do teste e não por asserção (o teste declarado dá erro sob o mutante); vale, mas um teste de recusa explícito seria mais firme.
- Os 5 testes do item em `tests.test_hooks.Hooks` (`leitura_com_variavel_*` e `fixtures_da_leitura_com_variavel`): OK.

Suíte: a branch ainda não tem PR. A suíte inteira fica para o CI do PR, e este parecer não afirma CI verde. Na integração, o título do PR leva `[afrouxa-regra]`, porque o controle protegido do R-CONFORMIDADE fica mais frouxo, e o rótulo é do dono.
