---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-testes-remocoes
commit: 62e4d937986da8485e3a71563eec624df52bed98
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 (E1.2567, PR 1561, revalidação do delta 67cccf15..62e4d937)

Delta: só T-2 e T-8 em `docs/avaliacoes/auditoria-testes-2611-remocoes.md` (os A1 e A2 do parecer anterior). Sem teste nem código mudado. De `62e4d937` ao head `bfc9c5ef` só muda `docs/reviews/`.

Conferi contra o código da branch:
- A1 aplicado: `tests/config.json:716` traz a frase "maior ou menor" de `docs/regras/R-DECISAO.md`; `tests/test_pergunta_maior_menor.py` cobra essa frase e 3 da skill `modo-iniciante`. T-2 agora diz que só as 3 da skill perdem guarda e a pergunta ao dono diz o mesmo.
- A2 aplicado: `tests/test_pre_push_patch.py` tem `CoberturaDaCatraca` (6 testes, linha 166); T-8 agora diz que ela e o módulo só saem se o dono descartar o patch PP1.
- À mão, no `62e4d937` (cópia limpa): `test_pergunta_maior_menor` e `test_pre_push_patch` (13 testes) OK; `test_forge.AntiDuplicacao.test_regra_so_na_fonte` OK.
- No head `bfc9c5ef`: `test_regra_so_na_fonte` cai (reproduzido local), porque `docs/reviews/v049-auditoria-testes-remocoes.md:16` copia a frase de `R-DECISAO.md`. No CI do run 49834685750, `suíte (python 3.12, parte 3/10)` e `bateria` ficaram vermelhos pelo mesmo motivo. Sem CI verde do head não gravo `ci:` (G3).

## Achados
- A1 (bloqueante) docs/reviews/v049-auditoria-testes-remocoes.md:16 · copia a frase de R-DECISAO e derruba `test_forge.AntiDuplicacao.test_regra_so_na_fonte` no CI do head; citar o ID `R-DECISAO` ou reticências, como a avaliação faz. Dono: o review (fora do domínio do QA).

## Critério → teste → resultado
| Critério | Teste (conferência) | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 de T-2 aplicado e correto | `config.json:716` e as 4 asserções do módulo | guarda única | passou |
| A2 de T-8 aplicado e correto | `CoberturaDaCatraca`, 6 testes, condiciona a saída ao descarte do PP1 | guarda única | passou |
| CI do head verde | `gh pr checks 1561`: parte 3/10 e bateria vermelhas | n/a | falhou (A1, fora do QA) |

Vermelho antes do verde e mutação: não se aplicam (nenhum teste ou regra nova). Janela de carga: não se aplica.
