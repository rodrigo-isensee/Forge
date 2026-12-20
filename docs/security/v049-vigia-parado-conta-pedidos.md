---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-vigia-parado-conta-pedidos
commit: b5224c3129ed949f8779b51f91f2434582ddff95
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (PR 1607, gargalo no aviso de time parado, E1.3004)

Volta 1, pelo delta 81760dae..b5224c31 (`forge-check parecer delta`); a 1ª rodada (aprovado, sem achado) fica no git. No domínio, só a frase do item 7 da ADR 0003 sobre o empate dentro do PR composto; fora dele, a spec de mutantes (duas guardas novas em `hooks/vigia.py`: a ordem de contagem e a divisão do composto) e `tests/test_vigia_parado.py` (empate com entrada assimétrica e empate no composto). `hooks/vigia.py` não mudou. `tests.test_vigia_parado`, `tests.test_hook_vigia` e `tests.test_hook_vigia_f4` nesta cópia: 89 testes, OK. CI do head: suíte (10 partes), baterias, instalação e mutação da spec do diff verdes; falta só a bateria que espera os pareceres.

- ci: b5224c3129ed949f8779b51f91f2434582ddff95 verde

Afrouxamento real: não. A frase nova só descreve o desempate que o código já fazia (`max` sobre o dicionário em ordem de inserção, o composto partido em `/` na ordem da lista fixa `PAPEIS`, `hooks/vigia.py:700-701` e `:788-798`). Nenhuma guarda sai; o teto de 280, a lista positiva do papel e a proibição de texto livre seguem. O rótulo `afrouxa-regra` segue com o dono (R-CONFORMIDADE).

## Gatilhos
Gatilhos: hook em hooks/ (vigia, saída que entra no contexto do modelo), emenda da ADR 0003 item 7

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Delta conferido:

- **A ADR bate com o código.** Sonda local sobre `vigia.gargalo`: dois `review/QA/segurança` dão `gargalo review: 2 PRs`; `QA/segurança` e `review/segurança` dão `gargalo segurança: 2 PRs`; `segurança`, `QA/segurança` e `review/QA` dão `gargalo segurança: 2 PRs`. O papel continua saindo só da lista fixa.
- **Testes e mutantes.** A entrada assimétrica mata a contagem invertida (com ela, o empate ficaria com QA); a divisão do composto tem guarda própria. Os dois estão na spec do diff, verde no CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, sonda local sobre a função (no scratchpad do revisor), os testes do vigia e o CI do head. O scanner de segredos, o de workflows e o SAST não estão no PATH (lacuna); o delta não traz segredo, dependência nem workflow.
