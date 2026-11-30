# Faixa hooks/conformidade.py: conferência dos 6 cartões (v048 E14.340)

Conferido em 29/11 na `develop` em `31ddb406955a61308387028d16428a9efb4d2e76` (merge do #1000), por `git log --grep`, `gh pr list --state merged --search` e leitura de `hooks/conformidade.py`. Ordem da fila: `docs/melhoria/quadro-faixas-2911.md` (branch `melhoria/v048-quadro-faixas`).

| Fila | Cartão | Situação | Prova |
|---|---|---|---|
| 1/6 | HOOK-PROPRIA-COPIA | pendente: feito nesta branch (`melhoria/v048-faixa-conformidade`) | nenhum código da `develop` lê o `agent_id` no `conformidade`; as sondas S1 e S4 de `docs/security/hook-propria-copia-sandbox.md` liberavam; as fixtures `propria-copia-*` falham na base (5 falhas) |
| 2/6 | ROTULO-PELO-TIME-BARRADO | depende do dono: quem barra é o classificador do modo automático do Claude Code, não hook do Forge; a parte de regra entrou pelo #1000, e a exceção do time só vale depois do cartão ROTULO-PELO-TIME-FERRAMENTA | #1000, merge `31ddb406`, commit `781c01b0` |
| 3/6 | C1B2-PROTOCOLO-VAZIO | entregue: o Jarvis fecha | #995, merge `0170703e` (`GIT_ALLOW_PROTOCOL` vazio e `GIT_NO_LAZY_FETCH=1` em `SEM_PROTOCOLO`) |
| 4/6 | HOOK-LEITURA-COM-VARIAVEL | pendente | o `conformidade` da `develop` ainda recusa `$D` numa linha com ação crítica (recusa vista nesta etapa) |
| 5/6 | CUSTO-HOOK-REDUZIR | pendente | sem PR mesclado que reduza o custo medido pelo corpus (`tests/apoio_volta_unica.py`) nem o tempo de `hooks/ordens.py` |
| 6/6 | HOOKSPATH-SO-LEITURA | pendente; aguarda a decisão de limpeza de 28/11 (juntar em HOOK-LEITURA-COM-VARIAVEL) | `hooks/conformidade.py` recusa toda palavra com `core.hookspath`, também `git config --get` |

## HOOK-PROPRIA-COPIA nesta branch
Um comportamento: na sessão do Forge, o Write, Edit, MultiEdit e NotebookEdit de subagente (`agent_id`) cujo caminho real cai na raiz da sessão fora de uma cópia, ou numa cópia de `wt/` (pasta com `.git`) cujo nome não termina no `-<papel>` do `agent_type` (com o sufixo `-2`, `-3` do `forge-copia`; o papel no meio, vindo do nome da branch, não conta; papel vazio, como `forge:`, não tem cópia), recusa. A ligação simbólica da própria cópia para a raiz recusa pelo caminho real. Fica de fora, como limite declarado: o Bash (a grafia do shell não se fecha por texto), dois agentes do mesmo papel entre si e o `.git/` da raiz no `denyWrite` (decisão do dono, R-DECISAO).
