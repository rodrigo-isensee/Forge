---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-rodada-dirigida
commit: 7ab81379a307493720befb967e9889c86f5aca38
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (rodada dirigida na prova de mutação, PR 1288, volta 1, E1.795)

Gatilhos: controle do Forge (a prova de mutação que o `forge-check entrega --mutantes` aceita).

- delta lido: `forge-check parecer delta` de 32f94b83..7ab81379; no domínio, só `bin/forge-check` (`RODADA_DIRIGIDA` e `motivo_da_mutacao`). Relidos `dirigir`, `limitar`, `com_log` e `main` em `bin/forge-mutante`, para conferir que toda rodada com `--base` e spec imprime `base= mb=` no log antes de qualquer corte.
- ci: `gh pr checks 1288` no head 7ab81379: suíte 10/10, bateria, instalação e catraca verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo do dono.
- rodado aqui: `tests.test_forge_mutante_log_branch` (12 testes, OK) e a sonda S3 da rodada anterior, fora da árvore, com a ferramenta da branch.
- afrouxa: não.

## Achados anteriores
- A1 (bloqueante): fechado. `motivo_da_mutacao` (bin/forge-check:4363) recusa a rodada dirigida pela raiz, a linha `base= mb=` que `dirigir` (bin/forge-mutante:1308) imprime antes de `fora do diff:` e de `testes fora dos módulos do diff:`, e que `com_log` grava no log pelo preâmbulo. A S3 de novo: `--base` num commit da branch depois da spec sai rc=0 com o equivalente, e o motivo agora é "rodada dirigida (`--base`): a prova é a spec inteira"; com `--base` no Base-sha e com a spec inteira, rc=2 (inválido), como antes. O teste `test_base_que_corta_o_teste_do_equivalente_sai_verde_e_a_entrega_recusa` reproduz a sonda.

Nenhuma rodada dirigida passa como prova inteira: o `base=` sai só nos ramos de `--base` (com spec, em `dirigir`; sem spec, `conferir` e `cobertura` retornam antes do log de prova), e a regex roda nas linhas já sem espaço de borda. O efeito colateral é recusar também o `--base` no Base-sha, que rodaria tudo; a prova da entrega já é a spec inteira, sem `--base`, então nada se perde.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Varredura de segredo, SAST e de workflow fora do PATH (lacuna registrada; o delta não toca workflow nem dependência).
