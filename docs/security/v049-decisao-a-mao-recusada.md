---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: 5a5fffa3be0dd8255d3fb8eea20225e5de189501
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-19
---
# Revalidação de segurança: v049, DECISAO-A-MAO-RECUSADA-NA-HORA (PR 1579, E1.2926, volta 4)

Delta lido: `forge-check parecer delta`, intervalo `fd516a36..5a5fffa3`, sem o que veio da base. No domínio entra só `bin/forge-testes`. Fora do domínio fica `tests/test_testes_tocados.py`. A volta E1.2892 (as 3 revisões, o CI e o conflito) e o merge da develop E1.2920 só mexem no mapa de testes. `hooks/conformidade.py` não muda desde o parecer anterior: o diff `fd516a36..5a5fffa3` do arquivo sai vazio. A rodada anterior (aprovada, head fd516a36) está no git.

afrouxamento real: não

Gatilhos: controles-do-forge (`hooks/conformidade.py`: M1 de portão, DECISAO-A-MAO-RECUSADA-NA-HORA; sem mudança no delta).

- ci: 5a5fffa3be0dd8255d3fb8eea20225e5de189501 verde

## Delta contra os achados anteriores
- A1 e A2 (recomendados, link simbólico pendente e link duro): continuam fechados. Nada do código que os fechou mudou.
- `bin/forge-testes`: o conflito se resolveu com as duas listas. Contei os nomes de módulo em `fd516a36` e em `5a5fffa3`: nenhum saiu. Entraram `test_jarvis_forge_gh_token`, `test_forge_copia_worktree_link`, `test_pareceres_status_replay` e `test_hist_parecer_sha_nao_commit`, todos da develop. Contra a develop `685b1958`, o PR só acrescenta `test_decisao_a_mao_recusada` em `FORGE_CHECK` e em `RODAM_OS_HOOKS`, além da entrada `bin/forge_dono\.py`. O mapa só aumenta o que roda localmente. Não tira teste nem guarda, e o CI roda a suíte inteira de qualquer forma.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte e mutação: o CI do PR no head 5a5fffa3 (run 50490145965, `headSha` conferido) está verde, com as 10 partes, a instalação e as oito specs de mutação do diff. Só faltam `bateria` e `catraca`, que esperam este parecer e o rótulo. Localmente, `tests.test_decisao_a_mao_recusada` e `tests.test_testes_tocados` deram 263 testes, OK (1 pulado), rc=0. As ferramentas de varredura não estão no PATH. Isso não pesa aqui, porque o delta não tem workflow, dependência nem segredo.
