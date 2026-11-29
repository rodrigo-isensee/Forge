---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.48.1
branch: melhoria/marca-0.48.1
commit: 78bc920077189e83976029d726aa328073855636
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: a leva da 0.48.1 contra a main (release-0.48.1 E2.2)

Gatilhos: hook de conformidade, hook parecer, `bin/forge-check`, `bin/forge_pareceres.py`, workflow da catraca, `.devcontainer/devcontainer.json` e `scripts/preparar-estacao.sh`. Cada item tem o parecer de segurança `aprovado` do próprio PR.

O intervalo é `origin/main` (tag `v0.48.0`)`..78bc9200`, com 75 commits e 287 arquivos. São 30 PRs mais a marca #989. Os pareceres anteriores da marca (`docs/security/v048-marca-0.48.1.md`, a rodada em `9b015044` e a volta em `78bc9200`) ficam no git e continuam valendo. Este parecer junta a leva inteira e confere o caminho da promoção.

## Leva contra a main
- **Regras afrouxadas:** os PRs da leva são 940, 944, 947, 952, 956-960, 962-965, 967-971, 973-975, 977, 979-986 e 989. Cruzei essa lista com os PRs mesclados que têm o rótulo `afrouxa-regra`. Saem dez: #940, #944, #947, #952, #964, #969, #971, #977, #982 e #984, que é a lista de referência. O afrouxamento real fica só no #984, por decisão do dono de 14/11 (Q1). Os outros nove tocam controle protegido sem afrouxar nada, e o #977 aperta.
- **Rótulo e arquivos protegidos:** li pelo GitHub os arquivos de cada um dos 21 PRs sem rótulo, incluindo #983, #985 e #986, que entraram depois da primeira rodada. Nenhum toca `VIGIADOS_DO_ROTULO` (`tests/catraca.py:48-50` e `:1420`). Na leva, `tests/config.json`, `hooks/hooks.json` e `docs/regras/` têm diff vazio, então nenhuma invariante nem regra com ID saiu.
- **Workflows:** a leva só toca `.github/workflows/catraca.yml:76`, onde entra `permissions: {}` no agregador. `ci.yml` não muda. Não há `pull_request_target`. Os 23 jobs usam `ubuntu-26.04` em repositório público.
- **Container (#965):** `.devcontainer/devcontainer.json:32` passa a abrir a cadeia com `mktemp -d &&`. O comando manual da mensagem de erro agora baixa o script da `main` pela URL fixa, em vez de rodar a cópia gravável em `/workspaces/Forge`, e isso fecha um caminho em que o root executaria um arquivo que o agente pode gravar. O clone sai com `credential.helper=` vazio e sem prompt, e nenhum segredo entra. Em `scripts/preparar-estacao.sh:198`, a regex do PATH ficou mais estrita, e o efeito é só de ordem de PATH.
- **R-CUSTO:** procurei nas linhas acrescentadas fora de `docs/` chamadas a API de modelo pago, chaves, `claude -p`, `curl`, `wget`, `urlopen` e runner pago. Nada apareceu. Nenhum manifesto de dependência mudou.
- **Segredos:** a mesma busca, por padrões de token do GitHub, chave de nuvem, chave privada e token de chat, não acha nada nas linhas acrescentadas.
- **Chamada nova de git em pasta do agente:** `hooks/conformidade.py:2803` roda `cat-file -e` com `SEM_TRANSPORTE` (`hooks/conformidade.py:305-308`). Esse comando não atualiza o índice nem aplica filtro, então não abre o vetor do G1. Nas outras funções, `hooks/_comum.py` e `hooks/parecer.py` mantêm a mesma contagem de chamadas a `git(` da main.

## Caminho da promoção
- **Checks exigidos:** os rulesets ativos exigem `bateria`, `bateria (python 3.14)` e `catraca` na `homolog` e na `main`, os mesmos da `develop`. Os jobs `agregador` (`bateria`), `bateria-python-tres-quatorze` e `catraca` seguem com esses nomes. `ci.yml` dispara em `pull_request` sem filtro de base e em `push` para as três branches, e `catraca.yml` dispara em `pull_request`. Os mesmos checks valem, então, nos PRs `develop → homolog` e `homolog → main`.
- **CI do Revisar-sha `78bc9200`:** o run 46215159564 (CI) e o run 46215159664 (Catraca) terminaram em `success`. Depois dele, a branch só ganhou pareceres em `docs/`, o que confere com o `git diff --stat 78bc9200..99b93f72`.

## Risco conhecido (sem bloquear a leva)
- **G1** (alto, explorável) é o achado do levantamento SEG-GIT-FORA-DO-SANDBOX. O `git()` de `bin/forge-check:600-610` roda sem neutralizar fsmonitor, ganchos e filtros. Os hooks o chamam fora do sandbox, numa pasta que o agente indica, e a configuração dessa pasta pode executar comando no computador do dono. O furo já está no `v0.48.0`: `origin/main:bin/forge-check:600` traz o mesmo `git()`. A leva não o cria nem o amplia, porque a única chamada nova em pasta do agente é a `cat-file -e` acima. Segurar a 0.48.1 não reduz a exposição da `main`. O conserto é a E14.184 do v048, com dono `forge:tech-lead`. Concordo em não bloquear.

## Riscos aceitos e ferramentas
Não há risco aceito. Usei leitura estática, os diffs contra a main, a busca de custo e de segredos por padrões, os rótulos, os arquivos dos PRs e os rulesets lidos pelo GitHub, e os runs do Revisar-sha. Não estão no PATH: `gitleaks`, `osv-scanner`, `semgrep`, `zizmor`, `actionlint` e `trivy`. Registro isso como lacuna e não instalei nada.
