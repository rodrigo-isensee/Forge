---
tipo: qa
contrato: 1
pedido: v051
branch: melhoria/v051-arquivar-historico
commit: ade50ef8cebe9f01f2cf8035cb191e264a520b7d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-11
---
# QA: v051 (E2.8, PR 1405, E2.2 arquivar-historico), revalidação no head ade50ef8

Aprovado. O único bloqueio do parecer anterior (A2, teste que somava a raiz outra e dobrava a chave sobre a develop) está resolvido: o teste agora lê só a raiz, que já lê `docs/pedidos/arquivo`.

- ci: ade50ef8cebe9f01f2cf8035cb191e264a520b7d verde

## CI
Head ade50ef8: run 48823511742 concluído com sucesso, todos os jobs verdes (só os de push na develop e a cobertura informativa ficaram `skipped`). Os checks `bateria` e `catraca` esperam os pareceres.

## O que mudou (delta eafbbf2c..ade50ef8)
- Domínio do QA: `tests/test_arquivar_historico.py` (70f941bf): removida a cópia `outra` e a soma; `depois = erros_dos_pedidos(raiz)`. Mantém a fronteira (2 erros antes, mesmas chaves depois).
- O resto do delta é o merge da develop (dd80f4f5: `forge_erros`, E2.1/E2.6) e pareceres; `bin/forge-check` e o código de `arquivar-historico` não mudaram, então a prova ponta a ponta no v049 e os mutantes M4 a M23 do parecer anterior seguem valendo. `bin/forge_erros.py` da branch é idêntico ao da develop; o TETO de 1000000 não subiu.
- Reproduzi a condição que falhava: sobre o `forge_erros` da develop, `cd tests && python3 -m unittest test_arquivar_historico test_forge_erros`: `Ran 75 tests ... OK`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Linhas somadas iguais; protegidas e etapas listadas ficam | testes do parecer anterior; ponta a ponta no v049 | multiconjunto, data vazia + DECISÃO | passou (código sem mudança) |
| Arquivo gravado antes de o pedido perder linhas | test_falha_ao_gravar_o_arquivo_deixa_o_pedido_igual | falha de fsync | passou |
| TETO não sobe | test_arquivo_acima_do_teto_da_leitura_recusa_e_nada_muda | acima do teto | passou |
| forge_erros lê os dois | test_erros_lidos_sao_os_mesmos_com_a_chave_do_pedido | chave do pedido de origem | passou (A2 resolvido) |

Bug `v051-arquivar-historico-teste-erros-dobra-com-a-develop` fechado.
