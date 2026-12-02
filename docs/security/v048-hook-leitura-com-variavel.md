---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-hook-leitura-com-variavel
commit: 91cb36195ab80d3c0894d07af489096f6ba3c4e1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048, HOOK-LEITURA-COM-VARIAVEL (E14.1387 sobre E14.1371)

Instância diferente da autora, cópia própria no head 91cb3619. Escopo: `hooks/conformidade.py` (`nome_atribuido`, `leitura_com_variavel`, `GIT_SO_LE`, `GH_PR_SO_LE`, `CACHE_DO_GH`) e os testes novos de `tests/test_hooks.py`. O portão só tira a recusa de construção não modelada (`hooks/conformidade.py:2576`). As demais regras continuam valendo na linha.

## Gatilhos
Gatilhos: controle protegido (hook `conformidade`, R-CONFORMIDADE), afrouxa recusa (título com [afrouxa-regra], rótulo do dono).

## Achados
- A1 (recomendado) hooks/conformidade.py:1101 · `&&` antes da atribuição a aceita como certa: `grep -q z y && f=a; git diff $f` libera e, se o grep falha, `$f` vem do ambiente (a sonda local grava com `f=--output=<arq>` herdado). Aceitar só `^` ou `;` antes. O teste em tests/test_hooks.py:2968 muda junto.
- A2 (recomendado) hooks/conformidade.py:1089 · não explorável: um nome minúsculo já exportado (`https_proxy`, `no_proxy`) aceita a atribuição e troca o proxy do gh na linha. Não grava, a saída passa pelo filtro do sandbox e o TLS segue fim a fim. Sugestão: recusar os nomes `*_proxy`.

## Sondas

## Detalhe dos achados
A1. Evidência: `hooks/conformidade.py:1101` (prefixo `(?:^|;|&&)`). Caminho: a atribuição depois de `&&` só roda se o comando anterior der certo. O uso depois de `;` roda sempre, e aí `$f` é o valor herdado do ambiente, que a prova não vê. Na função, `grep -q zzz y && f=a; git diff $f` e `cat y && f=a; git diff $f` dão True. Sonda num repositório descartável, com `f=--output=<tmp>/escrito` no ambiente: o arquivo é criado. Hoje o agente não consegue pôr uma variável no ambiente do shell da chamada (o estado não persiste e o arquivo de ambiente da sessão é protegido), por isso o achado não é bloqueante. Mesmo assim, quebra a garantia declarada ("no mesmo shell") e deixa o resultado depender do ambiente. Severidade: baixa. Correção mínima: prefixo `(?:^|;)` em `nome_atribuido` (o `&&` depois continua aceito) e um caso de abuso por fonte condicional (`x && f=a; uso`, `cd /r && f=a; uso`). A fonte `cd /r/wt && f=a.md; {}` de `tests/test_hooks.py:2968` passa a ser recusa ou vira `cd /r/wt; f=a.md; {}`. Esforço: P. Dono: autor do E14.1371.

A2. Evidência: `hooks/conformidade.py:1089`. O desenho deixa os nomes maiúsculos de fora porque eles mudam o programa. Os minúsculos de proxy, quando já exportados (é o caso deste ambiente), também mudam: a atribuição sem `export` altera a variável exportada. Não há escrita nem ganho realista (a saída passa pelo proxy do sandbox e o túnel é TLS). Severidade: informativa. Correção opcional: recusar `NOME_DA_LINHA` terminado em `_proxy`. Esforço: P. Dono: autor.

Tentativas sem achado (todas recusadas ou inofensivas): atribuição em subshell, em grupo, em pipe e em segundo plano; uso antes da atribuição; laço usado depois do `done`; `done` a mais; valor com `-`, `$`, aspas, espaço, curinga ou chave; `f[0]=` e `f+=` (o segmento não é leitor); `cd -P`; `cd` com variável de valor inerte; `XDG_CACHE_HOME` com `..` ou antes de outro programa; `git rev-parse --short=$f`, `--sq-quote`, `-q -- $f`; `>(…)`, `>& y`, `|&`, `time`, `command`, `!`. Curinga e chave depois de `git merge-base|rev-parse` e de `gh pr list|run view` escapam da checagem de curinga, mas nenhuma opção desses subcomandos grava nem roda programa. `cd` literal seguido de `git diff` roda o `diff.external` do repositório de destino, o mesmo que a linha sem marcador crítico, que o hook já não avalia: não há capacidade nova.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Os 3 testes de abuso novos rodaram localmente com OK (`test_leitura_com_variavel_da_linha_libera`, `_recusa_toda_escrita`, `_nao_grava`). Sem PR aberto, a suíte inteira fica para o CI do PR, e este parecer não afirma CI verde. A varredura foi estática, por leitura e por sondas da função, sem ferramenta externa.
