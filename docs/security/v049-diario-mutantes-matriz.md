---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-matriz
commit: 932c73c3cbd5c6fcd28becd58130f4a19303d023
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049-diario-mutantes-matriz (E1.1794, PR 1433, revalidação)

Gatilhos: workflow do GitHub (`.github/workflows/diario.yml`), entrada `PARTE` pelo ambiente no programa do passo.

## Delta lido
`forge-check parecer delta` sobre `9bf5dc2c..932c73c3` (volta E1.1787): no domínio, só `.github/workflows/diario.yml:114` e `:122-126`; fora do domínio, `tests/test_diario_mutantes_matriz.py`, `tests/test_suite_partes.py` e a spec de mutantes. Depois do 932c73c3 o PR só tem commits de parecer (`gh pr view 1433 --json headRefOid` = 932c73c3).

O programa do passo agora recusa `PARTE` fora de `("1", "2", "3")` com `sys.exit(<mensagem>)` (rc 1) antes de montar a fatia; o `run` do passo roda no shell padrão com `-e`, e o redirecionamento `> "$RUNNER_TEMP/fatia.txt"` não esconde o código de saída, então o passo e o job falham, e o `cartao` (`:147`) abre a issue. A mensagem só ecoa `repr(PARTE)`, valor da matriz literal, sem segredo. Permissões, `persist-credentials: false`, ações fixadas e o job `cartao` não mudaram.

Sonda local do programa extraído do passo no 932c73c3: `PARTE` 1, 2, 3 dão rc 0 com 20, 19 e 19 specs, disjuntas (0 repetidas na união); 4, 0, -1, ` 1`, `1.0`, `x` e ausente dão rc 1 com 0 linhas e a mensagem.

## Achados anteriores
- A1 (recomendado) `diario.yml:122`: corrigido em `diario.yml:124-126` (sondado acima; mortos pelos mutantes M10 e M11 do log do Controlador).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 932c73c3 verde (run 49095203091, `headSha` 932c73c3, conclusão success; run 49095203101 Catraca success); só `bateria (espera parecer)` e `catraca (espera rótulo)` aguardam este parecer e o rótulo do dono. Mutação e pronto rodados pelo Controlador fora do sandbox no 932c73c3 (o `forge-mutante` no sandbox recusa por carga fixa 1.00, o que não conta como reprovação): `forge-mutantes-...-devops-engineer.log` com `head=932c73c3...`, 12 de 12 mortos, rc=0; `forge-pronto-...-devops-engineer.log` com `head=932c73c3...`, OK, rc=0 (python 3.14; o 3.12 é provado pelo CI).
- ci: 932c73c3cbd5c6fcd28becd58130f4a19303d023 verde

Ferramentas: `forge-check parecer delta`; `tests.test_diario_mutantes_matriz` local no 932c73c3 (4 testes OK); sonda da fatia acima. Faltaram no ambiente as ferramentas de varredura de workflow e de segredo (lacuna registrada; o delta não traz segredo, ação nova nem permissão nova).
