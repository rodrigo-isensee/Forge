---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: 105e0b467b7a7c40abdd535ce0eeae82b110d0ed
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-19
---
# Revalidação de segurança: v049, DECISAO-A-MAO-RECUSADA-NA-HORA (PR 1579, E1.2962, volta 5)

Delta lido com `forge-check parecer delta --base develop`, intervalo `5a5fffa3..105e0b46`, sem o que veio da base. No domínio só entra `bin/forge-testes`. Fora dele fica `tests/test_testes_tocados.py`. O delta é o merge da develop `edd14bfe` que resolveu o conflito em `bin/forge-testes` mantendo as duas entradas. `git diff 5a5fffa3 105e0b46 -- hooks/` sai vazio, então `hooks/conformidade.py` não muda. A rodada anterior (aprovada, head 5a5fffa3) fica no git.

afrouxamento real: não

Gatilhos: controles-do-forge (`hooks/conformidade.py`: M1 de portão, DECISAO-A-MAO-RECUSADA-NA-HORA; sem mudança no delta).

- ci: 105e0b467b7a7c40abdd535ce0eeae82b110d0ed verde

## Delta contra os achados anteriores
- A1 e A2 (recomendados, link simbólico pendente e link duro): seguem fechados. O código que os fechou não mudou.
- `bin/forge-testes`: o conflito se resolveu com as duas entradas, `test_forge_copia_limpar_worktree` (vinda da develop) e `test_decisao_a_mao_recusada` (do PR). Contra a develop `edd14bfe`, o PR só acrescenta `test_decisao_a_mao_recusada` em `FORGE_CHECK` e em `RODAM_OS_HOOKS`, mais a entrada `bin/forge_dono\.py`, igual à rodada anterior. Nenhum módulo sai. O mapa só amplia o que roda localmente e o CI roda a suíte inteira. Não há mudança de comportamento.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O CI do PR no head 105e0b46 (run 50514395674, `headSha` conferido) está verde: as 10 partes da suíte, a instalação e as specs de mutação do diff. Só falta `bateria (espera parecer)`, que depende deste parecer. Localmente, `tests.test_testes_tocados` e `tests.test_decisao_a_mao_recusada` deram 263 testes, OK (1 pulado), rc=0. As ferramentas de varredura não estão no PATH. Isso não pesa aqui, porque o delta não tem workflow, dependência nem segredo.
