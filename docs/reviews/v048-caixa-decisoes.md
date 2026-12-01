---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-caixa-decisoes
commit: f083eaa62205d420246f093d4651afa9012580c3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.1031, PR 1098, caixa única das decisões do dono)

Diff lido: `e71f97ba..f083eaa6` (Base-sha do brief), 6 arquivos, +99 -9.

## CI
- ci: f083eaa62205d420246f093d4651afa9012580c3 verde

`gh pr checks 1098` no head: suíte 1 a 10/10, bateria (passos, verificações longas, python 3.14, espera parecer), instalação, teto de pulados, árvore já provada e catraca (conferência) em `pass`; fora da linha, como o brief manda, `catraca` e `catraca (espera rótulo)`, que esperam o rótulo do dono.

## O que conferi
- `bin/forge-check` só acrescenta: a linha de uso, o parágrafo da ajuda, o `--abertas` no parser e o ramo em `executar`, que delega a `forge_dono.cmd_abertas` (já existente, sem mudança de lógica). A única linha mudada fora disso é a extração de `raiz_dos_pedidos`, equivalente ao trecho inline do `status` (mesma condição e mesmo padrão); o `status` passa a chamá-la.
- `bin/forge_dono.py`: só a docstring (o registro no forge-check deixa de ser "depois").
- Testes `CaixaDeDecisoes` de ponta a ponta por subprocesso com ambiente limpo e `-I`: ordem por peso, a pergunta respondida fora, o pedido do projeto ignorado quando o `--raiz-pedidos` é dado, a linha única sem pendência e o rc 1 da pasta de pedidos por link simbólico (ramo de falha). Rodei `tests.test_forge_dono.CaixaDeDecisoes` e `tests.test_forge_status_estado.PeloForgeCheck`: 8 testes, OK.
- Mutantes (um por guarda mudada): `forge-mutante tests/mutantes/v048-caixa-decisoes.json`: M1, M2, M3 morreram; `forge-mutante tests/mutantes/v0481-s1-status-3.json --ids M22,M23`: os dois morreram, já apontando para as linhas de `raiz_dos_pedidos`.
- Fragmento `changelog.d/v048-caixa-decisoes.md` presente; o `CHANGELOG.md` não foi tocado.
- Tamanho (H1): cerca de 20 linhas de código, um comportamento.

## Achados
- A1 (recomendado) bin/forge-check:12121 · `decisoes --abertas` com `--pedido` ou `--sem-cartao` ignora as outras opções em silêncio (sonda: `decisoes --abertas --pedido x --sem-cartao` listou as 11 abertas de todos os pedidos, rc 0); recusar a combinação ou filtrar pelo `--pedido`.

## Parecer
Aprovado. O PR faz o que a etapa pede, só acrescenta ao `forge-check` (mais a extração equivalente de `raiz_dos_pedidos`), cobre as guardas com teste de comportamento e mutante morto e tem o CI do head verde. O A1 é recomendado e vira cartão depois do merge (`R-REVIEW`).
