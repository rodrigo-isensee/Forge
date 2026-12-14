---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-copia-base-objetos
commit: 1f75458474f3e49727858ac4cd7406f4f93db708
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-14
---
# Review de devops: v049 (PR 1487, corte C1 do COPIA-LEVE-DISCO, E1.2153)

- ci: 1f75458474f3e49727858ac4cd7406f4f93db708 verde via b5809b23c3241120bff3f065cee70fae4fc03faa

## Achados
- A1 (recomendado) bin/forge-copia:775 · livres_no_sandbox lê o allowWrite só dos settings.json do Forge e do repositório; o settings de usuário e o settings.local não entram. Se um deles liberar a pasta de estado, a recusa não dispara. Cartão depois do merge.
- A2 (recomendado) bin/forge-copia:837 · com gc.auto 0 e sem prune, cada fetch só soma pacotes e refs de branch reescrita seguem alcançáveis pelos objetos antigos: a base cresce sem limite. Falta um repack seguro (sem prune) e um limite de tamanho no atalho. Cartão depois do merge.

## Detalhes
Aprovado. A entrega não toca `.github/`, Dockerfile, compose nem IaC; o parecer cobre o que o brief pede.

- Local fora do sandbox: a base fica em `${XDG_STATE_HOME:-~/.local/state}/forge/objetos/<id>.git`. A recusa (`bin/forge-copia:795-799`) cobre `SANDBOX_RUNTIME`, o repositório, a pasta das cópias e o allowWrite dos dois settings.json versionados (hoje `~/.forge-contrib` e `/workspaces/.forge-contrib`, sem `~/.local/state`); compara pelo caminho real, e `objetos/`, a base e o `.novo` como link são recusados (`:803-806`). A criação passa pelo `.novo` e só vira base no rename; a trava usa flock e `O_NOFOLLOW`. Sobra o A1.
- Git sem configuração global: `git_fora` e o git de leitura rodam em `env -i` com `HOME=/dev/null`, `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_ALLOW_PROTOCOL=https` (o valor `none` do AMBIENTE é sobrescrito pelo último argumento do `env`), `core.hooksPath=/dev/null`, `core.fsmonitor=false`, `protocol.ext.allow=never`, `--no-lazy-fetch`, `gc.auto=0`. A URL do origin passa por lista positiva (`URL_DA_BASE`, fullmatch) antes de qualquer git tocar nela; a leitura do origin usa `git config --file`, que não executa nada.
- Efeito em disco: clone nu do origin com `--reference-if-able` do principal e `--dissociate`; o repositório público tem cerca de 27 MB no servidor e o `.git` do principal local tem 221 MB, então o custo único é desse porte, fora do sandbox, e o delta de cada cópia é medido nos cortes seguintes. Ver A2 para o crescimento.
- Efeito em rede: um clone ou um fetch de `+refs/heads/*`, só https para github.com, sem prune, teto de 600 s (rc 124 vira aviso, rc 1, e a base anterior fica). Sem credencial (HOME vazio, sem prompt): funciona em repositório público; em origin privado o fetch falha com aviso e rc 1, sem dano. Rede não pôde ser exercitada daqui (DNS bloqueado no sandbox desta sessão); o comportamento vem do código e dos testes do CI.
- Custo e CI: nenhum workflow, imagem nem serviço novo; sem custo (`R-CUSTO`). Sem `continue-on-error`, `[skip ci]` ou teste pulado no diff (`R-VERIFY`). O `MAPA` do `bin/forge-testes` inclui o teste novo.
- CI do head (G3): tudo verde, suíte 1 a 10, instalação 3.14, bateria (passos, 3.14, verificações longas), catraca (conferência), teto de pulados e árvore já provada; ficam fora, como o brief manda, `bateria (pareceres)` e `bateria` (esperam o parecer) e os `skipping` de push na develop. O run do `Revisar-sha` foi substituído pelo do descendente b5809b23, cujo diff sobre ele é só `docs/reviews/`, `docs/qa/` e `docs/security/` (conferido por `git diff --stat`).

## Custo e rollback
Zero minutos de CI novos além do run do PR. Volta: `forge-copia base --desligar` apaga a base (a cópia que a usa perde os objetos, ressalva do próprio texto da função); reverter o PR remove o modo. Não há migração nem deploy.
