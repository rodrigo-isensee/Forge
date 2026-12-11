---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ci-diario-m19-equivalente
commit: fb8ceb015e982a7f6dd029f207b571cb0329f61f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049 (E1.1513, PR 1396, M19 equivalente, PR 1 do CI diário)

- ci: fb8ceb015e982a7f6dd029f207b571cb0329f61f verde

## Escopo lido
Diff `34899e71..fb8ceb01` (merge-base com a develop igual ao Base-sha), um commit: `tests/mutantes/v0481-pedido-arquiva-3.json` (+1, o campo `equivalente` do M19) e o fragmento `changelog.d/v049-ci-diario-m19-equivalente.md`. Nada mais mudou: `de`, `para`, `testes` e os outros 7 mutantes da spec seguem iguais; `bin/forge-check` e os testes não foram tocados.

## Equivalência (leitura do código no head)
Troca: `etapas_do_proximo(texto, [], ...)` para `etapas_do_proximo(texto, historico, ...)` em `etapas_fechadas` (`bin/forge-check:9441`).
- Original (`historico=[]`): em `etapas_do_proximo` (9372-9387) `entregues` e `citam` ficam vazios; o estado é `entregue` (só pelas `conferidas`) ou `não verificável`.
- Mutante: o estado passa a `entregue` também quando a etapa está em `{etapa_entregue_na_linha(l) for l in historico}`, e a `em curso` quando uma linha que a cita tem verbo de início; o resto igual.
- `com_branch_mesclada` (9408-9412) só distingue `entregue` do resto: `em curso` e `não verificável` viram `FEITA` sob a mesma condição (a `[branch]` do texto, igual nos dois).
- `etapas_fechadas` (9443-9445) devolve `estado in FECHADAS or e in pela_linha`, e `pela_linha` já inclui o mesmo conjunto `{etapa_entregue_na_linha(l) for l in historico}` sobre o mesmo `historico`. A etapa que o mutante promove a `entregue` já entrava pelo `pela_linha`; `em curso` fica fora de `FECHADAS` como `não verificável`. O conjunto devolvido é idêntico para toda entrada: equivalência real, não teste fraco.
- O `bin/forge-mutante` (1488-1490) desmente o equivalente se o teste listado o matar (vira `inválido`), então a declaração segue conferida a cada rodada do diário. O teste listado existe (`tests/test_brief_tamanho.py:232`) e a forma do campo atende `CHAVES_DO_EQUIVALENTE` (189, 427-428: texto de 20 caracteres ou mais).

## Checklist
1. Faz o que a etapa pede (PR 1 da sonda E1.1499): o M19 deixa de ser sobrevivente sem afrouxar guarda; nada além.
2. Regras: `R-QA` aceita equivalente com justificativa; sem custo (`R-CUSTO`); sem nada de projeto (`R-NEUTRO`); fragmento do changelog no lugar certo, sem editar o `CHANGELOG.md`.
3. Legível: a justificativa cabe numa linha e cita as funções que a provam.
7. Testes: sem código novo; a spec segue com 8 mutantes e o teste do M19 continua listado. CI do head verde.
9. Commit: Conventional Commits em português, um só.
11-13. Sem teste de ausência, falso de `git`/`gh` ou flag no diff.

Tamanho (H1): 0 linhas de código.

## Parecer
Aprovado. A equivalência vale pela leitura do código: o `historico` que o mutante passa só reproduz o que `etapas_fechadas` já soma por `pela_linha`. CI do head `fb8ceb01` verde em todos os checks concluídos, fora `bateria (espera parecer)`, que aguarda este parecer. A troca expõe uma redundância (o mesmo conjunto entra por dois caminhos), mas simplificar o `bin/forge-check` não cabe neste PR.
