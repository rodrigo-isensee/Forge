---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-rotulo-depois
commit: 39ed70e121e6acb94aff8769d0b44848f7fccd93
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (E14.1428, PR 1139, revalidação no head 39ed70e1)

Delta lido: `forge-check parecer delta docs/reviews/v048-abrir-pr-rotulo-depois.md`, intervalo `28881621..39ed70e1`, no domínio só `tests/mutantes/v048-abrir-pr-arquivos.json` (M1 e M8) e `tests/mutantes/v048-abrir-pr-arquivos-2.json` (N3). Não há código de produção no delta.

## Verificação
- CI: o GitHub Actions está em queda parcial e não houve run no head 39ed70e1. O run do descendente 9fb08925, que só traz o parecer de segurança, está `in_progress` e as partes da suíte do PR ainda não foram enfileiradas. Por isso o parecer sai **sem a linha `ci:`**. O `forge-check pr` recusa o aprovado até ela entrar, e o merge espera o CI verde.
- A1 da rodada anterior foi resolvido. Cada `de` novo aparece uma vez só em `bin/forge-abrir-pr`: M1 na linha 202, M8 na 109 e N3 na 201. O `bin/forge-mutante --conferir --todas` não lista mais nenhuma spec `v048-abrir-pr-*`; as 26 linhas que sobram são de outras specs, já pendentes. O `python3 -m unittest tests.test_forge_mutante.ConferirTodas` passou (6 testes OK), e esse é o teste que derrubava a parte 6/10.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-abrir-pr-arquivos.json` matou M1 a M8. `bin/forge-mutante tests/mutantes/v048-abrir-pr-arquivos-2.json` matou N1 a N5; o N6 (linha 234) morreu por erro do teste, mas está fora do delta e não muda nesta volta.
- As guardas continuam com o mesmo sentido. M1 desliga a conferência de `arquivos:` com o brief selado, M8 tira só a isenção dos derivados e mantém a do dono, e N3 desliga a falta de brief sem selo. Os testes declarados de cada um continuam sendo os mesmos.

## Parecer
Aprovado no mérito do delta: ele corrige só o A1 e não traz nada novo. Falta a linha `ci:` com o CI verde do head (ou `verde via` o descendente 9fb08925, que só mexe em `docs/security/`), que entra quando o Actions voltar.
