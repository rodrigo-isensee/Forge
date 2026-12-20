---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-hist-prefixo
commit: 09fa208332515b0b9201d01772de6d11230ccace
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (TESTE-HIST-PARECER-INSTAVEL, PR 1610, E1.3020)

Escopo: o diff `24c36577..09fa2083` (um commit, `09fa2083`): `tests/test_hist_parecer_sha_nao_commit.py` (+25/-2) e o fragmento `changelog.d/v049-teste-hist-prefixo.md`. Nenhum código de produção, hook, workflow ou dependência; `bin/forge-check` intocado. Mesmo escopo da E1.3018.

## Gatilhos
Gatilhos: nenhum direto (só teste); o teste cobre a guarda HIST-PARECER-SHA-NAO-COMMIT (A5 do modelo `docs/security/ameacas/v049-hist-parecer-sha-nao-commit.md`), revista aqui para dizer se alguma asserção afrouxa.

## Achados

## Sondas

## Detalhe dos achados
**Afrouxamento: não há.** A guarda (`bin/forge-check:3005` e `:3010`) aceita `<h>` só minúsculo, de 7 a 40, e exige `x.startswith(h)`.
- `tests/test_hist_parecer_sha_nao_commit.py:107`: o subcaso maiúsculo troca `x[:8].upper()` por `maiusculo(x)` (`:35-38`). Quando `x[:8]` tem letra (cerca de 97,7%), `maiusculo(x)` é exatamente `x[:8].upper()`: a asserção é idêntica. Quando `x[:8]` é só de dígitos, o antigo `upper()` era o próprio prefixo válido (a guarda o tira com razão: falso vermelho, não defeito); o novo usa o menor prefixo com letra, maiúsculo, que a guarda recusa. A propriedade A5 (maiúsculo não tira) passa a ser provada em 100% das rodadas, não em 97,7%.
- `:113-122`, teste novo: busca determinística de um parecer cujo blob começa por 8 dígitos (`sha_do_blob` reproduz o blob que `parecer()` grava, de `test_revisor_wt.py:36`, e `:118` confere que é mesmo só dígitos), prova que esse prefixo tira a linha (o vermelho de antes, fixo) e que o maiúsculo com letra não tira. Sem `skip`, sem variável de ambiente; a busca sem acerto levanta `StopIteration` (erro, não verde falso).
- Os demais subcasos de A5 (`x[:6]`, `deadbee`, `x2` com o mesmo prefixo de 8) ficaram intactos.

Observação, sem achado: a sonda com `re.I` na regex de `:3005` passa a suíte do arquivo (16 OK), porque `x.startswith(h)` em `:3010` já é sensível à caixa; o mutante é equivalente no comportamento, e o teste não o precisa matar.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head `09fa2083`: run 50586906636 (CI) success, 23 checagens SUCCESS e 5 SKIPPED; só `bateria (espera parecer)` pendente. Local: `python3 -m unittest tests.test_hist_parecer_sha_nao_commit` 16 OK; sonda `re.I` revertida (árvore limpa). `gitleaks` ausente no PATH (lacuna; o diff não tem segredo, só teste e changelog).
