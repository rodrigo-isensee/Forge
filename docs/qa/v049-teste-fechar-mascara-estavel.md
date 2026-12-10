---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-fechar-mascara-estavel
commit: a783b1807ae6e71a8138fec0092068a1d6d33ed2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049-teste-fechar-mascara-estavel (E1.1222)

- ci: a783b1807ae6e71a8138fec0092068a1d6d33ed2 verde

Diff 9e5c478d..a783b180: só `tests/test_fechar_check_da_arvore.py` e o fragmento do changelog; `bin/forge-fechar` não muda (o mascarar fica).

## Achados
- A1 (recomendado) bin/forge-fechar:557 · a regra `gh[pousr]_|github_pat_` do mascarar não tem teste que a mate: apagada a linha, `tests.test_fechar` inteiro (116 testes) segue verde, pois os testes usam `token=ghp_…`, pego por outra regra. Lacuna anterior ao PR; vira cartão.

## Critério → teste → resultado
Sem especificação de UX: o critério é o defeito TESTE-FECHAR-MASCARA-GHU-INSTAVEL (o teste não cai ao acaso quando a pasta sorteada forma token mascarado).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Pasta com token é sorteada de novo e o teste passa | `SorteioComToken.test_s2_com_ghu_na_primeira_pasta_sorteada_continua_verde` | 1.ª pasta com `ghu_`; a rejeitada é apagada | passou |
| Os 13 testes de `CheckDaArvore` seguem verdes | `tests.test_fechar_check_da_arvore` (14 testes, local, `FORGE_SUITE_PROCS=1`) | n/a | passou: `Ran 14 tests … OK` |
| O sorteio não esconde falha real do mascarar | ver "Sorteio e mascarar" | token vazado | sem perda de poder; lacuna antiga em A1 |
| Limite de 20 sorteios não gera instabilidade | ver "Limite de 20" | esgotamento | passou (análise) |

## Cenários e resultado real
**Vermelho antes do verde.** `forge-testes --vermelho 9e5c478d --modulos test_fechar_check_da_arvore` sai "nenhum teste prova a mudança": esperado, pois a mudança é só de teste (o próprio teste fica no HEAD, só o changelog volta à base). Vermelho feito à mão, em cópia limpa do head (`git archive`), três mutações no teste:
- M1 setUp sem o `mock.patch` do sorteio: `FAIL: …SorteioComToken.test_s2_com_ghu_na_primeira_pasta_sorteada_continua_verde`, `FAILED (failures=1)`.
- M2 `if not MASCARADO.search(pasta)` trocado por `if True`: mesmo teste cai.
- M3 `range(20)` trocado por `range(1)`: mesmo teste cai.
Os 13 testes antigos não caem nas três (a instabilidade deles é por sorteio; o teste novo a força de forma determinística).

**Sorteio e mascarar.** O sorteio só afasta pastas com token; não toca o log nem o mascarar. O teste já não detectava vazamento de token (compara o caminho com a linha mascarada do log), então não perde poder. Mutante M4: apagar a regra `gh[pousr]_` do mascarar em `bin/forge-fechar` não derruba `tests.test_fechar` (116 testes, OK) nem o módulo alterado: lacuna antiga, registrada em A1, não introduzida nem agravada pelo PR.

**Limite de 20.** O `mkdtemp` sorteia 8 caracteres de `[a-z0-9_]`; a chance de formar `gh[pousr]_` é da ordem de 1e-4 por sorteio, então 20 seguidos é desprezível. Se o `TMPDIR` já formar o token, o erro é determinístico e claro (`RuntimeError` com o caminho e "troque o TMPDIR"), não intermitente. `github_pat_` não sai do `mkdtemp` (o alfabeto é minúsculo; a regra é conservadora). O padrão pega também `ghp_` no fim do sufixo, o que sorteia de novo sem necessidade, sem dano. O `mock.patch` é restaurado ao sair do `setUp`; a pasta rejeitada é apagada.

**CI.** `gh pr checks 1368`: tudo verde (suíte 1 a 10/10, instalação, catraca, teto de pulados, pareceres) fora `bateria (espera parecer)`, que aguarda este parecer. Nenhum teste pulado por mim.
