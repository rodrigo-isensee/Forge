---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-porcelain
commit: ca81313db045221924c8a412f2922e6bc4526082
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 E1.718 (PR 1280, forge-atualizar lê o porcelain -z)

Escopo: diff `3f1c3735...ca81313d` (4 arquivos): `bin/forge-atualizar:49-62` (`mudancas_nao_salvas` chama o git direto com `status --porcelain -z`), o teste novo em `tests/test_atualizar_tropecos.py:59`, a spec `tests/mutantes/v049-atualizar-porcelain.json` e o fragmento do changelog.

## Gatilhos
Gatilhos: guarda que analisa entrada (lista de mudanças não salvas antes de a atualização mexer na árvore do projeto).

## Achados
- A1 (recomendado) bin/forge-atualizar:53 · com `status.showUntrackedFiles=no` na config do usuário o arquivo novo some da lista e a guarda passa; o `git add -A` do forge-upgrade o commita na branch do upgrade, que vai ao PR. Correção: `-unormal` na chamada e teste com essa config.
- A2 (recomendado) bin/forge-atualizar:53 · não explorável: o rc do git é ignorado e git com erro (índice corrompido) dá lista vazia (falha aberta); o forge-upgrade --simular barra o mesmo erro antes de mudar algo. Correção: rc != 0 trata como sujo e para.

## Sondas

## Detalhe dos achados
**O que o brief pediu.** (1) Nome hostil que esconda mudança: nenhum. Sondas sobre `mudancas_nao_salvas` do head, em repositório temporário: nome com quebra de linha (`a\nb.txt`), com seta (`x -> y`), com aspas e barra (`"q\".txt`), com espaço inicial (` lead`), renomeado para `novo\n-> "z".txt` e renomeado para `R  ok` com a origem recriada; todos saíram na lista, com o nome exato, e a lista nunca ficou vazia com mudança presente. Com `-z` cada entrada traz o status em `[:2]`, que o nome não alcança, e NUL não cabe em nome de arquivo; o consumo da entrada seguinte só ocorre em `R`/`C` na coluna de status. Nome não UTF-8 (`n\xff.txt`) levanta `UnicodeDecodeError` e encerra sem mexer em nada (falha fechada; igual ao código anterior, que usava o mesmo `text=True`). (2) Config do usuário: com `-z` o `core.quotePath` não se aplica (sonda com `á b.txt` e quotePath=true: nome exato); `status.short`, `status.branch`, `status.relativePaths` e `status.submoduleSummary` não mudam o porcelain v1 (sondas); `status.renames`/`diff.renames` em `false` ou `copies` dão a origem e o destino como entradas próprias ou o par R, ambos tratados. A única config que muda o resultado é `status.showUntrackedFiles=no` (A1). (3) Hook: `git status` não roda hook; o `core.fsmonitor` pode executar programa, mas só vem da config local do repositório ou do usuário, que já é confiança do dono, e a chamada anterior (`fv.git`) tinha a mesma exposição, então o PR não muda a superfície. O ambiente (`GIT_DIR` e afins) é herdado como em todas as outras chamadas do script.

**A1.** Evidência: `bin/forge-atualizar:53`; sonda com `GIT_CONFIG_GLOBAL` contendo `status.showUntrackedFiles=no` e só `novo.txt` não versionado: `[]`; com `-unormal`: `?? novo.txt`; e `git add -A` com a mesma config passa o arquivo para `A  novo.txt`. Caminho: não há atacante; o dono com essa config (comum em repositório grande) e um arquivo não versionado e não ignorado (anotação, credencial fora do `.gitignore`) roda `forge atualizar`; a guarda passa, o `forge-upgrade` (`bin/forge-upgrade:147`, mesma forma) também, e a migração faz `git add -A` e commita o arquivo na branch `forge/upgrade-<nova>`, que o fluxo sugere enviar por `gh pr create`. Falha anterior ao PR, mas na linha que o PR reescreveu. Severidade: baixa. Correção mínima: acrescentar `-unormal` (sobrepõe a config) à chamada da linha 53 e um teste em `NaoSalvas` com `status.showUntrackedFiles=no` na config que espere o arquivo novo na lista. Esforço: P. Dono: o autor do item. `bin/forge-upgrade:147` tem a mesma forma, fora do delta: cartão.

**A2.** Evidência: `bin/forge-atualizar:53`, `r.returncode` não é lido; sondas com índice corrompido e com `GIT_DIR` inexistente, ambas com `base.txt` alterado: `[]`. Caminho: nenhum realista; o passo seguinte que muda a árvore é o `forge-upgrade --simular`, cujo `git()` usa `check=True` (`bin/forge-upgrade:23-27`) e para no mesmo erro antes de trocar plugin ou árvore. Severidade: informativa no efeito, mas guarda que falha aberta é dívida. Correção mínima: se `r.returncode != 0`, devolver lista não vazia (ou sair com a mensagem do stderr). Esforço: P. Dono: o autor do item.

Testes rodados no head: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_atualizar_tropecos.NaoSalvas` (3 testes, OK) e as sondas acima num script fora da árvore que carrega `bin/forge-atualizar`. A suíte inteira vale pelo CI do head ca81313d: `gh pr checks 1280` com todos os checks do PR em pass (suíte 10/10, instalação, bateria, catraca), exceto `bateria (espera parecer)`, pendente por desenho até este parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais em repositório temporário e o git local; varredura de segredos não se aplica (diff sem configuração nem credencial).
