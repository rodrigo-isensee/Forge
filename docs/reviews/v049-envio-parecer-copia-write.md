---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-envio-parecer-copia-write
commit: bce5d59d3e47369be5436584a56547c74b81bcc0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (PR 1465, E1.2050)

1.ª rodada, lista completa. Cartão E1.2039 (F3 da triagem E1.2036); diff contra o Base-sha c61cbc5a9: 4 arquivos, 1 commit.

## Sondas

## Parecer
Aprovado, sem achados.

- Escopo: o item 2 de `skills/briefs-e-conferencia/envio-de-parecer.md` ganha só a frase pedida (cópia pelo Write, nunca por `cp`, em chamada própria, separada de outro Write); não toca `bin/forge-check`, não afrouxa. A frase bate com o código: o PostToolUse `autoria` de `hooks/conformidade.py` registra só o que o Write gravou, e sem registro o `publicar` recusa (M9.1).
- Tamanho (H1): 1 linha de documentação, fora testes; 1 comportamento.
- Testes: classe `ReceitaDaCopiaPorWrite` com 2 testes, verdes no head (`python3 -m unittest tests.test_publicar_sonda_s1`: 4 testes, OK). Ler o texto é a única forma de testar uma regra de receita em Markdown; o `item_2` afirma que há exatamente uma linha `2. ` e que ela cita `.forge/pareceres/<pedido>/<tipo>.md`.
- Mutante CW1 (o autor não rodou): o `bin/forge-mutante` recusou pela carga da máquina (load1/nproc 1.00, teto 0.75). Apliquei a troca `de`→`para` da spec à mão (1 ocorrência) e rodei os 2 testes: `FAILED (failures=2)`, mutante morto; arquivo restaurado. `bin/forge-mutante --conferir --base c61cbc5a9`: "o trecho de cada spec do diff está no lugar"; `--cobertura --base c61cbc5a9`: sem condição descoberta.
- Fragmento `changelog.d/v049-envio-parecer-copia-write.md` presente; `CHANGELOG.md` e versão intocados.
- Commit em Conventional Commits, em português, com a etapa.
- ci: bce5d59d3e47369be5436584a56547c74b81bcc0 verde
