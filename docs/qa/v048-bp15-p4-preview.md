---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p4-preview
commit: abc46418dfee53e73b219c2d15ff881614dcc7af
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 BP15 P4, preview por PR no modelo de CI (E14.1189, PR 1115, revalidação da volta 1)

- ci: abc46418dfee53e73b219c2d15ff881614dcc7af verde

`gh pr checks 1115` no head abc46418 (igual ao `gh pr view`): suíte 1 a 10 de 10, teto de pulados, instalação python 3.14, catraca (conferência), verificações longas, pareceres e passos, todos `pass`; só `bateria (espera parecer)` pendente, que espera o parecer.

## Delta lido
`forge-check parecer delta` (61a0d8eb..abc46418): `ci.yml` (`du -sLm --apparent-size -- "$PASTA"`), `tests/test_modelo_ci.py` (5 casos novos), `tests/mutantes/v048-bp15-p4-preview-2.json` (M8 a M11) e o fragmento do changelog. O que não mudou não foi relido.

## Critério → teste → resultado (só o delta)
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Teto segue link dentro da pasta (segurança S1) | Preview.test_link_dentro_da_pasta_conta_o_apontado | link para fora da pasta | passou (M8); vermelho na base |
| Teto segue link quando a pasta é link (S2), arquivo e diretório | Preview.test_pasta_que_e_link_conta_o_apontado | PASTA é link | passou (M8); vermelho na base |
| Teto mede tamanho aparente (esparso de 500 MB) | Preview.test_arquivo_esparso_conta_o_tamanho_aparente | esparso | passou (M9); vermelho na base |
| Push não roda só pela cláusula do evento (meu A1) | Preview.test_push_nao_roda_nem_com_o_repositorio_igual | evento push com repo igual | passou (M10) |
| Pasta com nome de opção é medida (meu A2) | Preview.test_pasta_com_nome_de_opcao_e_medida | PASTA `-dist` | passou (M11) |

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho 61a0d8eb --modulos test_modelo_ci`): `vermelho: base=61a0d8eb9821 head=abc46418dfee módulos=test_modelo_ci`; revertidos à base: changelog.d, docs de parecer, ci.yml; `contagem: não prova (passa na base)=32; prova (asserção)=3`. Os 3 de link e esparso provam (H=ok, B=falha). Os outros 2 casos novos (push com repo igual, `-dist`) passam na base porque protegem guardas que a base já tinha (cláusula do evento e `--`); a prova deles é a mutação (M10, M11), não o vermelho. Nenhum cai no head.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-bp15-p4-preview.json tests/mutantes/v048-bp15-p4-preview-2.json --base 61a0d8eb`): `base=61a0d8eb9821 mb=61a0d8eb9821 rev=abc46418dfee`; M1 a M11 todos `morreu` (M8, M9, M11 em ci.yml:84; M10 em ci.yml:77). Nenhum sobrevivente; os dois mutantes que apontei (cláusula do evento, `--` do du) agora têm teste e morrem.
- Conferência da lista contra o diff: a linha mudada do `du` tem M8 (`-L`), M9 (`--apparent-size`) e M11 (`--`); a linha do `if` já tinha M1 a M3 e ganhou M10. Sem linha de guarda mudada sem mutante.
- Suíte do módulo no head: `python3 -m unittest tests.test_modelo_ci`, 35 testes, OK. O restante da bateria vem do CI (linha `ci:`).
- Os achados A1 e A2 recomendados do parecer anterior estão resolvidos; sem achado aberto.
- Declarar seguro é fora do meu domínio (`R-SEGURANCA`); S1 e S2 da segurança ganharam teste (links), sem afirmar segurança.
