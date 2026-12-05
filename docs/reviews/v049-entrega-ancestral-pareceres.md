---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-ancestral-pareceres
commit: 87409a672c88d914dd1ee9a8e30aa63f858c9e58
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.579, PR 1262, cartão ENTREGA-REVALIDACAO-HEAD-DE-PARECER)

- ci: 87409a672c88d914dd1ee9a8e30aa63f858c9e58 verde

## Achados
- A1 (recomendado) bin/forge-check:3943 · as cláusulas `len(pais) != 1` (merge depois de X) e `not nomes` (commit vazio) não têm teste de comportamento; M3 só muta o `all(...)`. Um caso com merge de parecer depois de X fecharia a lacuna (cartão nas ideias).

## Parecer
Aprovado no head 87409a67.

- Escopo da exceção do dono: o diff (`git diff --stat d2dd4dd2...87409a67`) toca `bin/forge-check` só na conferência da entrega (`so_pareceres_depois`, `parecer_sobre_o_codigo`, a linha do `isento` em `linhas_de_entrega` e o `Revisar-sha` como Desde em `cmd_entrega_conferir`), o teste novo, a spec de mutantes, o fragmento de changelog e 1 linha do mapa `FORGE_CHECK` em `bin/forge-testes` (o módulo novo no mapa; infraestrutura de teste, não comportamento). O corpo do PR diz "só em bin/forge-check": o mapa é a exceção natural.
- Um comportamento, cerca de 35 linhas de código, dentro do teto H1.
- Falha antes, passa depois: com o `bin/forge-check` do Base-sha, `tests.test_entrega_ancestral_pareceres` dá 5 falhas em 14 (os 4 casos que o PR lista mais `test_brief_de_codigo_com_revisar_sha_nao_encurta_o_intervalo`); no head, 14 OK. Vizinhos `test_selo_e_entrega` e `test_forge_check_entrega`: 227 OK.
- Guardas: 8 linhas de guarda mudadas, M1 a M8, um por linha, cada um com o teste do ramo de falha; a isenta (`or {}`) é equivalente atrás do `ancorado`. Os testes rodam o `forge-check` em subprocesso com `-I` e ambiente limpo. A mutação é do CI.
- Fragmento `changelog.d/v049-entrega-ancestral-pareceres.md` presente; corpo do PR com os 9 ataques e o teste de cada um.
- Segurança (cito, sem refazer, `R-SEGURANCA`): o M2 deixa de exigir o registro de autoria para o parecer ancorado sobre X com só pareceres depois; um commit só de parecer gravado pelo próprio autor depois de X depende da barreira do hook `conformidade` sobre as pastas de parecer. O PR declara esse risco; o juízo é do parecer de segurança.
