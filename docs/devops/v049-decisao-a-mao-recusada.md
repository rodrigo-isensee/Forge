---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: 9fae41781cd217ece20a54079396224eb7bf2d07
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-17
---
# Parecer de devops: v049, DECISAO-A-MAO-RECUSADA-NA-HORA (PR 1579, E1.2674)

Gatilho: controle do Forge (`hooks/conformidade.py`) e custo do corpus no CI. Escopo: diff `origin/develop...9fae4178`. Nenhum arquivo de `.github/`, `Dockerfile*`, `compose*` ou IaC mudou; o foco é `bin/forge-testes`, `docs/hooks-fixtures.md`, `tests/apoio_volta_unica.py` e `tests/provas/v0479-corpus-custo.md`, fora da lista do brief.

afrouxamento real: não

- ci: 9fae41781cd217ece20a54079396224eb7bf2d07 verde

## O que conferi
- **CI do head (G3):** `gh pr checks 1579` no head 9fae4178: suíte 3.12 partes 1 a 10, `teto de pulados`, `instalação`, `mutação (lista das specs)` e as cinco `mutação (specs do diff)` (v048 selo 1 e 2, v049 decisão à mão 1, 2 e 3) concluídas e verdes. Maior parte da suíte: 7m06s (parte 7/10), as outras entre 3m27s e 6m00s. Fora do que o brief isenta (`bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, esperando parecer e rótulo), o único vermelho é a tentativa 1 do job `catraca`, de uma execução anterior; a `catraca (conferência)` seguinte está verde.
- **`bin/forge-testes`:** só acrescenta `test_decisao_a_mao_recusada` à lista FORGE_CHECK e a `RODAM_OS_HOOKS` (o teste importa o hook e o `bin/forge-check`). Nada sai, nada é pulado, nenhum filtro afrouxa.
- **`docs/hooks-fixtures.md`:** acrescenta o prefixo `m1d-*` à lista de famílias do corpus; só documentação, coerente com os nomes dos casos.
- **Custo do corpus (`R-CUSTO`):** medida do interpretador 7176267 para 7177351 (+1084 passos; +0,380% sobre a base 7150166), subprocessos iguais (6816) e 557 execuções. Dentro da alçada de custo dos hooks (até +0,5%). A medida foi lida no CI (run 50159816985, parte 7/10, head 30a59ebd) com o desconto de 460 passos por nível do tmp, e a prova em `tests/provas/v0479-corpus-custo.md` traz a conta. Os commits seguintes (`9fae4178` é o da medida) só mexem em teste e mutante; a suíte do head 9fae4178 passou, o que confirma o teto. Sem minutos novos de CI além de um teste de unidade e cinco specs de mutante (45s a 1m05s cada, em paralelo).
- **Ameaças A1-A11 contra os testes e os mutantes:** A1 a A10 têm caso em `tests/test_decisao_a_mao_recusada.py` (dicionário de bloqueios, nas duas sessões, projeto e pasta de controle, o que cobre a trava do A7), mais os testes de link de pasta e link duro (A9), o gerador hook × leitor (A6) e o orçamento de 1 MB (A11). Os mutantes `v049-decisao-a-mao-recusada`, `-2` e `-3` cobrem as guardas listadas na seção "Mutantes que têm de morrer" do modelo de ameaças e passaram no CI.
- **Fluxos legítimos L1-L8:** L1 (`fc-anotar-decisao-jarvis-libera`), L2, L3, L4, L5, L6 (brief e pedido novo), L7 (`DECISÃO TÉCNICA`) e L8 (NFD e `\u200b`) têm caso de código 0 em `LIVRES`, rodado nas duas sessões. B1 e B2 ficaram registrados como cartões, fora deste PR.
- **Ajustes de teste fora do brief, um a um:**
  - `cpb-jarvis-edit-pedidos-libera.json`: o `new_string` deixa de ser `DECISÃO DO DONO #` (que agora a trava recusa) e vira `nota do jarvis #`; o caso segue provando que o Jarvis edita o pedido. A decisão nova à mão passou a ser coberta pelos `m1d-*`.
  - `v048-historico-sem-remover-selo.json` e `-2.json`: a troca `if False: return False` virou `return True` (o antigo ficou equivalente com as edições lidas num lugar só). O mutante ficou mais forte, não mais fraco.
  - `tests/test_hooks.py` `de_escrita`: exclui das fixtures "decididas só pelo caminho" as 15 que trazem `DECISÃO DO DONO`, porque agora a decisão depende do arquivo do fixture. É redução da verificação de paridade por caminho, mas essas fixtures seguem rodando no corpus normal; nenhum controle foi afrouxado.

## Veredito
Aprovado. Sem achado bloqueante nem recomendado. O CI do head está verde fora dos checks que esperam o parecer e o rótulo.
