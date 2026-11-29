---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-reinicio-sem-envio
commit: 6e3e4d29cbb81efd2f6234d2758607a504c6c3b0
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (O6 PR-1, reinício sem envio), revalidação da volta 1 (E14.205)

Delta lido (`forge-check parecer delta`, `fbe7c9f0..6e3e4d29`): no domínio só `scripts/jarvis-forge` (funções `copias_a_conferir` e `recusar_se_nao_enviado`); fora do domínio, os testes novos em `tests/test_forge.py`, os mutantes `-2`/`-3` e o fragmento do changelog. A rodada anterior fica no git (`ea9f276a`).

Gatilhos: execução fora do sandbox (o script roda no terminal do dono) sobre conteúdo gravável pelos agentes (`.git/config` e `.git/hooks` dos clones em `~/.forge-contrib`).

## Estado dos achados anteriores
- A1 (bloqueante): corrigido em parte. `core.fsmonitor` e `filter.*.(clean|smudge|process)` estão fechados: a leitura `git config --includes --name-only --get-regexp` (`scripts/jarvis-forge:251`) não executa nada, segue `include.path` (S5) e casa chave com caixa mista e subseção com ponto (S6). O `status` leva `-c core.fsmonitor=false` (`:257`). Os testes de abuso com fsmonitor e `filter.x.clean` em repositório real no TMPDIR passam. Continua aberto o objetivo do A1 ("nenhuma config com comando passa"): ver A3 e A4 abaixo.
- A2 (recomendado): corrigido. Caminho e branch saem com `printf %q` em todas as sugestões (`:253`, `:261`, `:265`). Há teste com espaço no caminho e `;` na branch.
- Review A1 e A2 (lidos pelo lado da segurança): não há sugestão de push em `develop|homolog|main|HEAD solto` (`:263`). O aviso de `agentes.json` não lido não abre caminho novo (o `sys.exit(0)` só encolhe a lista ao `~/Forge`).

## Achados
- A3 (bloqueante) scripts/jarvis-forge:257 · o `status` atualiza o índice e roda o hook `post-index-change` do clone (`.git/hooks` ou `core.hooksPath`, ambos graváveis pelo agente no sandbox), fora do sandbox, sem fsmonitor nem filter: a recusa da `:251` não o pega (S3, S4).
- A4 (bloqueante) scripts/jarvis-forge:257 · clone com `extensions.partialClone` e `remote.origin.url=ext::<comando>` (com `protocol.ext.allow=always`) e objeto do HEAD ausente: o `status` faz busca preguiçosa e executa o comando no host; a lista de negação da `:251` não cobre (S8).

## Sondas
- S3 · repositório em `/tmp/claude-0/sonda/r3` com `.git/hooks/post-index-change` (`touch .../MARCA_S3`) e `touch a.txt`; a recusa da `:251` e o `rev-list`/`status` da `:256-257` copiados literais · espera: recusado ou nenhum comando executado · obtido: `PASSOU` e MARCA_S3 criada
- S4 · igual ao S3 com o hook em pasta própria e `git config core.hooksPath <pasta>` · espera: idem · obtido: `PASSOU` e MARCA_S4 criada
- S5 · `include.path` para arquivo com `[core] fsMonitor = touch ...` · espera: recusado · obtido: `RECUSADO`, sem marca
- S6 · `[Filter "Y.z"] Clean = touch ...` no `.git/config` · espera: recusado · obtido: `RECUSADO`
- S8 · `r8` com `extensions.partialClone=origin`, `remote.origin.promisor=true`, `protocol.ext.allow=always`, url `ext::sh -c touch% .../MARCA_S8`, árvore do HEAD apagada; `git -C r8 -c core.fsmonitor=false status --porcelain -uno` · espera: nada executado · obtido: MARCA_S8 criada

## Detalhe
**A3 e A4 (alta).** O caminho é o mesmo do A1: um agente com instrução injetada grava no próprio clone (S1 da 1ª rodada) e o dono executa o comando no host ao abrir o `jarvis-forge`. A lista de negação é a forma frágil. A família "config ou arquivo do `.git` que leva o git a executar" tem mais membros: hooks disparados pela escrita do índice, transporte da busca preguiçosa, auxiliar remoto. Correção mínima (dono: autor do PR, E14.160), nas cópias que não são o `~/Forge`:
1. Lista de permissão em vez de lista de negação: ler `git -C "$d" config --includes --name-only --list` e recusar se vier qualquer chave fora de `core.repositoryformatversion`, `core.filemode`, `core.bare`, `core.logallrefupdates`, `remote.origin.url`, `remote.origin.fetch`, `branch.*.remote` e `branch.*.merge` (o que o `forge-copia clone` grava, conferido na cópia desta revisão), aceitando `core.repositoryformatversion` só com o valor `0`. Isso fecha de uma vez fsmonitor, filter, hooksPath, include, partialClone, promisor e protocolo.
2. Em todo `git` sobre essas cópias (`rev-list`, `status`, `symbolic-ref`), usar `GIT_NO_LAZY_FETCH=1 git --no-optional-locks -c core.hooksPath=/dev/null -c core.fsmonitor=false`. Conferido aqui: `--no-optional-locks` impede a escrita do índice e o hook do S3; `core.hooksPath=/dev/null` fecha o S4; `GIT_NO_LAZY_FETCH=1` fecha o S8 no git 2.43 desta estação.

Casos de abuso a virar teste (repositório descartável no TMPDIR, como os atuais): hook `post-index-change` em `.git/hooks`; o mesmo por `core.hooksPath`; partial clone com `ext::` e árvore ausente. Nos três, nenhuma marca criada e recusa citando a cópia. Esforço P. Obs.: `-c protocol.allow=never` não fecha o S8 (a chave `protocol.ext.allow` do repositório vence).

Suíte: CI do PR #988 no head `6e3e4d29`: bateria (pareceres, passos, python 3.14, verificações longas), catraca e instalação verdes; os 5 jobs da suíte ainda estavam pendentes quando li, então não afirmo CI verde. Rodei os 5 testes novos (`-k`): OK. `shellcheck scripts/jarvis-forge`: sem aviso.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: shellcheck; gitleaks e semgrep ausentes no PATH (lacuna sem impacto neste delta, que não traz segredo nem dependência).
