---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-rotulo-depois
commit: 39ed70e121e6acb94aff8769d0b44848f7fccd93
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048-abrir-pr-rotulo-depois (E14.1430, PR 1139), volta por delta

Gatilhos: controle do Forge (bin/forge-abrir-pr, conferência local antes do PR), isenção de escopo pelo patch do dono.

Delta lido: `forge-check parecer delta` de 28881621..39ed70e1: nenhum arquivo do domínio mudou; fora dele, só `tests/mutantes/v048-abrir-pr-arquivos.json` e `tests/mutantes/v048-abrir-pr-arquivos-2.json` (mais os pareceres de review e QA). `bin/forge-abrir-pr`, `tests/catraca.py` e os workflows estão iguais ao head revisado antes; nada foi afrouxado no delta: o PR segue abrindo em rascunho e a catraca segue exigindo o rótulo do dono antes do merge.

Achados anteriores:
- A1 (rodada 28881621): corrigido em 39ed70e1. M1 (`de` em `bin/forge-abrir-pr:202`), M8 (`:109`) e N3 (`:201`) casam de novo com a fonte e cobrem as mesmas guardas (conferência contra `arquivos:` do brief, derivados, brief sem selo); `tests.test_forge_mutante.ConferirTodas` passou localmente (6 testes OK) e `forge-mutante --ids` matou os três mutantes no head (M1, M8, N3: morreu).

CI: o workflow CI não rodou no head 39ed70e1 (queda parcial do GitHub Actions); só a Catraca rodou e passou. Este parecer não tem a linha ci: e não substitui o CI verde exigido para o merge (`R-FLUXO`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, leitura do diff, `unittest` do teste antes vermelho e `forge-mutante --ids` no head; varredores de segredo e de workflow fora do PATH (lacuna registrada; o delta não toca workflow nem segredo).
