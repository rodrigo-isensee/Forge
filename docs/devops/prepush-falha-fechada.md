# Proposta: pre-push do modelo falha fechada (PREPUSH-MODELO-FALHA-ABERTA, E14.595)

Defeito de segurança nos projetos. `templates/projeto/.githooks/pre-push:274` faz `local_hook="$(dirname "$0")/pre-push.local"`. Sem
`dirname` no PATH a substituição vira vazia, `local_hook` vira `/pre-push.local`, o teste `-x` falha e o envio segue sem a checagem do
projeto (falha aberta). O arquivo é da pasta de ganchos (do dono): esta é a proposta, sem edição dele.

Conserto: a pasta do gancho sai de expansão do próprio bash (`${0%/*}`), sem utilitário externo; sem barra no `$0`, é `.`. A linha deixa
de depender do PATH, então não há mais o caminho em que o gancho não acha o `pre-push.local` que existe.

## Diff

```diff
--- a/templates/projeto/.githooks/pre-push
+++ b/templates/projeto/.githooks/pre-push
@@ -271,7 +271,10 @@
 
 # Checagem própria do projeto: .githooks/pre-push.local executável; o forge-init (e a migração 0.47.1) o cria com o pronto
 # rápido da stack (lint, formatação e tipos, de stacks/<stack>/pronto.md), e o projeto o ajusta.
-local_hook="$(dirname "$0")/pre-push.local"
+# Sem dirname (utilitário ausente) a substituição vira vazia, local_hook vira /pre-push.local, o -x falha e o envio passaria sem a
+# checagem do projeto (falha aberta). A pasta sai de expansão do próprio bash; sem barra no $0, é a pasta atual.
+case "$0" in */*) hook_dir="${0%/*}" ;; *) hook_dir="." ;; esac
+local_hook="${hook_dir}/pre-push.local"
 if [ -x "$local_hook" ]; then
   if so_docs; then
     echo "pre-push: só texto (docs/**, .md, changelog.d/**) ou junção com a develop, sem código novo; lint e typecheck pulados (o CI roda tudo)"
```

## Comando para o dono

Extraia o bloco `diff` acima para um arquivo (ex.: `prepush.patch`) e, da raiz do repositório:

```bash
git apply prepush.patch
python3 -m unittest tests.test_pre_push_trava.ModeloFalhaFechada
```

## Teste

`tests.test_pre_push_trava.ModeloFalhaFechada` roda o gancho do modelo num repositório descartável com um `dirname` falso (sai 127, sem
saída) na frente do PATH e um `pre-push.local` que barra (exit 1). Espera: o envio sai 1 e o local roda. Enquanto a linha antiga
existir no modelo, o teste lê o bloco `diff` acima e o aplica a uma cópia; depois do patch do dono, roda direto no arquivo. Sem o
conserto o envio sai 0 e o local não roda (defeito reproduzido pelo mutante "volta ao dirname"). O segundo teste quebra cada guarda
tocada na cópia corrigida (voltar ao `dirname`; pasta vazia no caso com barra) e exige que a falha aberta volte.
