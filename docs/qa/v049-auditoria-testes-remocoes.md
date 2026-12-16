---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-testes-remocoes
commit: 62e4d937986da8485e3a71563eec624df52bed98
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 (E1.2567, PR 1561, revalidação no head 36a8851d)

- ci: 62e4d937986da8485e3a71563eec624df52bed98 verde via 36a8851d0bf41ecf31654b0ffd97475190af887c

Delta: `forge-check parecer delta` de `62e4d937` a `36a8851d` diz "nenhum arquivo do domínio mudou"; só mudam `docs/reviews/` e `docs/qa/` (diff do descendente, G3.7). O A1 bloqueante do parecer anterior (a cópia da frase de `R-DECISAO` na revisão) foi resolvido pelo review, que agora cita o ID.

- CI do run 49844199459 no head `36a8851d`: todos os checks concluídos e verdes (`suíte` partes 1 a 10 de 10, incluindo a 3/10, `teto de pulados`, `mutação`, `catraca (conferência)`, `instalação`, `árvore já provada na develop`), fora `bateria (pareceres)` e `bateria`, que esperam o parecer; `catraca` passou.
- À mão, cópia limpa no head: `python3 -m unittest tests.test_forge.AntiDuplicacao.test_regra_so_na_fonte` OK (1 teste), o que caía no head anterior.
- T-2 e T-8 já conferidos contra o código no parecer anterior (A1 e A2 aplicados); nada mudou neles.

## Critério → teste → resultado
| Critério | Teste (conferência) | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 de T-2 aplicado e correto | `config.json:716` e as 4 asserções de `test_pergunta_maior_menor` | guarda única | passou |
| A2 de T-8 aplicado e correto | `CoberturaDaCatraca`, 6 testes, em `test_pre_push_patch` | guarda única | passou |
| CI do head verde | `gh pr checks 1561` (run 49844199459) e `test_regra_so_na_fonte` | n/a | passou |

Vermelho antes do verde e mutação: não se aplicam (nenhum teste ou regra nova). Janela de carga: não se aplica.
