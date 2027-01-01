---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-pronto-nome-com-espaco
commit: a9f7b4d72bb8a72aa213df6f2551d151cddd82ef
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: pronto rápido com nome de arquivo com espaço (v052 E900.1596, PR 2072)

## Achados
- A1 (recomendado) stacks/python/pronto.md:9 · comando que o projeto juntou à linha `rapido` herda o glob desligado e o IFS trocado: laço em `scripts/*.sh` com `[ -e ] || continue` deixa de conferir e sai 0 (reproduzido). Avisar aqui, na node-react e no PR: comando próprio vai em linha separada do pre-push.local

## Sondas
- S1 · abertura nova + `for f in scripts/*.sh; do [ -e "$f" ] || continue; echo "$f"; done; true` · espera: a.sh e b.sh listados, como na abertura antiga · obtido: nada listado, rc=0, em bash e dash
- S2 · comando python com `IFS=,`, vazio ou só quebra de linha no ambiente, em bash e dash · espera: um argumento por nome · obtido: um argumento por nome, rc=0
- S3 · comando python em bash com BASH_ENV que troca ou apaga o IFS, 3 arquivos mudados · espera: nenhum nome se perde · obtido: os 3 nomes juntos num argumento só, caminho que não existe
- S4 · comando python duas vezes no mesmo shell · espera: não passar sem conferir · obtido: a 1.ª confere; a 2.ª para no `readonly`, rc=1 no bash e rc=2 no dash

## Parecer
Aprovado, com uma recomendação. Nas duas stacks a abertura é a mesma, e o resto do comando não mudou.

**IFS de partida.** O shell ignora o IFS do ambiente e começa com o padrão (S2), e o pre-push.local roda o comando num `bash -c` novo. Só um arquivo de partida (`BASH_ENV`) o mudaria. Nesse caso os nomes chegam juntos, num caminho que não existe (S3). Que a ferramenta real reprove esse caminho é o esperado, mas não foi executado.

**`readonly`.** Repetir a linha no mesmo shell barra, não passa (S4). Comando juntado que usa `IFS= read` também barra, com erro visível (rc=1 no bash, rc=2 no dash). O uso normal, uma vez por `bash -c`, não é afetado. A troca de `export` por `readonly` se sustenta: o valor novo não é exportado às ferramentas quando o IFS não vem do ambiente, e o mutante M3 da spec nova o prova.

**`-f`.** A linha não depende de glob do shell: os padrões (`"*.py"`, `"src/*.py"`, `"*.ts"`) vão entre aspas e quem os lê é o git. O efeito só aparece em comando que o projeto juntou (A1).

**O que era conferido.** Na python, lista vazia não roda ferramenta, só arquivo apagado confere o projeto inteiro e nome com traço chega com `./`. Na node-react, o teste do diff confere o mesmo.

**Troca à mão no projeto já criado.** O texto do PR está certo para toda versão que começa por `set -e; git`, e manda copiar o comando inteiro nas outras. Falta o aviso do A1. A troca só do começo numa versão anterior ao `core.quotePath=false` resolve o espaço, mas não o acento, que segue barrando como antes; copiar a linha inteira resolve os dois.

**M1 e M3 de `v048-pronto-falha-fechado.json`.** Provam o mesmo: seguem tirando só o primeiro `git diff`, com o mesmo teste. Só o texto em volta acompanha a abertura nova.

## Provas
- Testes do diff e vizinhos (`tests.test_stack_python` e três classes de `tests.test_prepush_k152`): 17 testes, OK.
- Mutação: os checks das duas specs do diff passaram no CI deste head.

Não verificado: ruff, mypy, eslint e prettier reais (não há na máquina); outros shells além de bash e dash.

- ci: a9f7b4d72bb8a72aa213df6f2551d151cddd82ef verde
