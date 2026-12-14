---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-quedas-aceitas
commit: 7e315d11485d7275cae534b748bc87e4f7c66b17
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2091, PR 1473, aviso do rascunho lista as quedas de contagem aceitas, volta 1, head 7e315d11)

Gatilhos: controle do fluxo de PR (`bin/forge-abrir-pr`, caminho do rótulo do dono da catraca), sem regra de `docs/regras/`, workflow nem `tests/catraca.py` tocado.

## Resumo
Volta por delta. A 1.ª rodada (aprovada em a86e4e25) fica no git. `forge-check parecer delta` no intervalo `a86e4e25..f70e3b33` diz: "delta: nenhum arquivo do domínio mudou · revalida: não". Fora do domínio só mudou `tests/test_forge_abrir_pr.py`. Os outros commits do intervalo são pareceres de outros portões (docs/qa, docs/reviews). O código revisado (`bin/forge-abrir-pr`) é o mesmo da 1.ª rodada.

- ci: 7e315d11485d7275cae534b748bc87e4f7c66b17 verde

**Achados anteriores.** A1 (recomendado, `tests/test_forge_abrir_pr.py:773`): **corrigido** em 7e315d11. Agora o `a2` afirma o aviso inteiro, com as 3 quedas de contagem, e o `a1` afirma que, sem queda, o aviso é igual ao de antes (`assertEqual` sobre os avisos). A igualdade exata fixa que só os 3 grupos do `QUEDA` saem no aviso, sem a cauda "Por quê:" da catraca. Isso foi lido no diff. O mutante não foi rodado de novo, porque esta volta foi só de delta.

## Riscos aceitos e ferramentas
Nenhum risco aceito.

Ferramentas: `forge-check parecer delta`; leitura do diff `a86e4e25..7e315d11` em `tests/test_forge_abrir_pr.py`; CI pelos checks do PR 1473.

Lacuna: gitleaks fora do PATH, não instalado (R-CUSTO). O delta é só teste, sem forma de segredo.
