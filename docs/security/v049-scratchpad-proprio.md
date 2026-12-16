---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-scratchpad-proprio
commit: b20645541b454272a933125863fc57cd7178ad1d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049, PR 1547 (E1.2448, pasta própria no scratchpad)

Lido o diff `e0218fbe..b2064554` (`bin/forge-check`, `bin/forge-testes`, `tests/test_brief_scratchpad_proprio.py`, `tests/mutantes/v049-scratchpad-proprio.json`, `changelog.d/v049-scratchpad-proprio.md`), no Revisar-sha.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`, `brief gerar`), saída lida por modelo (G-5).

Pergunta da etapa: a linha nova `- scratchpad:` deixa texto de fora entrar no brief? Não.

- `bin/forge-check:11934`: a pasta é `sem_controle(pedido_id)` + `-` + etapa; o id do pedido vem do frontmatter do pedido (texto do repositório, fronteira de confiança).
- `bin/forge-check:11935`: a linha só sai com `etapa` presente, do tipo código ou de parecer, e com `interpolacao_segura(pedido=pasta)`, que exige `NOME_SEGURO_DE_BRIEF` (`[A-Za-z0-9][A-Za-z0-9._-]*`, `fullmatch`, só ASCII) sobre a pasta inteira, etapa inclusa. Fora da forma, sem a linha e com aviso no stderr (o valor pelo `caminho_impresso`).
- Sondas locais (sobre a pasta inteira, com `-codigo`): quebra de linha com `- A1`, U+2028, U+202E, NEL, crase, espaço, `/../`, `-` no início e não ASCII: todas recusadas. NUL vira espaço pelo `sem_controle` e cai no `strip` do fim: a pasta sai `ex-codigo`, sem controle, na forma fechada (sem efeito no brief).
- Sem `/` na forma: a pasta não sai do scratchpad; `..` sozinho é impossível (o 1.º caractere é alfanumérico).
- Teste: `tests/test_brief_scratchpad_proprio.py` (5 casos, inclusive `$(touch_x)` no id fora da forma): rodado local, OK.

## Achados

## Sondas

## Detalhe dos achados
Sem achado de segurança. Observação de estilo (ao `tech-lead`, não bloqueia): o aviso reaproveitado de `interpolacao_segura` diz "PQ do executor não gerado" também quando é a linha do scratchpad que sai; é só diagnóstico no stderr.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais em Python sobre `sem_controle` e `interpolacao_segura`, o teste novo. CI do head `ca002f62` (run 49696385200) verde, fora `bateria (espera parecer)` e `catraca (espera rótulo)`.
