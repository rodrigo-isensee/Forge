---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-ci-apt-so-ubuntu
commit: bd53cb5d8688e169dacb6f9767495c984704c5a2
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-13
---
# Parecer de devops: v049, apt-get update só com as fontes do Ubuntu (PR 1422)

Gatilho: toca `.github/workflows/ci.yml`. Escopo: diff `13b03f58..bd53cb5d` (o passo do uutils nos dois jobs e `tests/test_ci_workflow.py`). Depois de bd53cb5d só há commits de parecer (head remoto e9743d91).

- O `update` passa a ler só `/etc/apt/sources.list.d/ubuntu.sources` (`Dir::Etc::sourceparts=/dev/null` tira os repositórios de terceiros do runner, como o da Microsoft). Os runners do ci.yml são todos `ubuntu-26.04`, que traz esse arquivo deb822 com main, universe e security; `rust-coreutils` e `gnu-coreutils` vêm do universe.
- Segue falhando fechado: `set -euo pipefail` antes do update, a instalação dos pacotes e as conferências de `env -a` e `--version` intactas; sem `continue-on-error` (R-VERIFY). Se o arquivo sumisse, o update não traria índice e a instalação reprovaria o passo.
- Custo (R-CUSTO): runner gratuito de antes, nenhum serviço, cache, artefato ou repositório novo; o teste A3 barra URL e fonte nova. Segurança: sem segredo, sem permissão alterada, sem ação de terceiros nova.
- As duas ocorrências ficam idênticas (teste A2) e o teste executa o `run` com `sudo` e `apt-get` falsos (update com rc 100 reprova o passo, sem instalar).
- CI do head lido por `gh pr checks 1422`: suíte partes 1 a 10, job de instalação, teto de pulados, catraca (conferência) e checagens do PR verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

- ci: bd53cb5d8688e169dacb6f9767495c984704c5a2 verde
