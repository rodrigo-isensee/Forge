---
tipo: revisao-seguranca
contrato: 1
pedido: v051
branch: melhoria/v051-arquivar-historico
commit: ade50ef8cebe9f01f2cf8035cb191e264a520b7d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v051 (E2.9, PR 1405, `forge-check arquivar-historico`), revalidação

Revalidação no head de código ade50ef8, pelo delta eafbbf2c..ade50ef8. O `forge-check parecer delta` deu "nenhum arquivo do domínio mudou" fora do que veio da develop. O A3 está resolvido e o CI do head está verde. Aprovado.

Gatilhos: controle protegido (bin/forge-check), registro do pedido (linhas protegidas pelo hook conformidade), escrita em arquivo.

- ci: ade50ef8cebe9f01f2cf8035cb191e264a520b7d verde

## Detalhe dos achados
Delta lido:
- O merge dd80f4f5 traz da develop (e6738ce2, PR 1404) só bin/forge_erros.py, seus testes, mutantes e pareceres. `git diff e6738ce2 ade50ef8 -- bin/forge_erros.py` sai vazio, então o arquivo é o mesmo já aprovado no parecer docs/security/v051-erros-le-arquivados.md. O `TETO` (bin/forge_erros.py:20) segue 1_000_000, conforme a decisão do dono de 2026-12-11 12:30.
- bin/forge-check e hooks/ não mudam em eafbbf2c..ade50ef8, então o `cmd_arquivar_historico` é o mesmo que a rodada anterior revisou. Nenhuma linha protegida sai, o arquivo é gravado antes de o pedido perder linhas e nenhum ataque reabre. Os dois merges não têm resolução de conflito (`git show --remerge-diff` vazio).
- 70f941bf (tests/test_arquivar_historico.py:94-99) tira a cópia simulada e compara só na raiz, que o forge_erros já lê com a chave do pedido de origem. `python3 -m unittest tests.test_arquivar_historico` no ade50ef8: 16 testes OK.

Achados anteriores:
- A1 (recomendado, não explorável): resolvido na rodada anterior. Sem mudança.
- A2 (recomendado): resolvido na rodada anterior. Sem mudança.
- A3 (bloqueante): resolvido. O CI do ade50ef8 está verde (run 48823511742, conclusion success, nenhum job vermelho).

## Riscos aceitos e ferramentas
Nenhum risco aceito. A revisão foi estática. Não rodei varredura de segredos nem de dependências: o delta não traz dependência nem credencial.
