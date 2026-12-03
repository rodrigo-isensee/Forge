---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-mutante-trocas-lista
commit: 3809089f73d147b33321584ad098a1a1ab40c702
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v048 (E14.1517, PR 1154, forge-mutante com trocas em lista)

## Gatilhos
Gatilhos: controle da fábrica (bin/forge-mutante, cobertura de guardas e catraca modo regras)

## Escopo lido
Diff `8adc3059..3809089f`: `bin/forge-mutante` (por_que_nao_cobre, por_que_a_troca_nao_cobre, casa), a spec `tests/mutantes/v048-mutante-trocas-lista.json`, os ajustes de `de` nas specs antigas (guarda-sem-mutante-4/5, v047-mutante-diagnostico) e os 3 testes novos em `tests/test_forge_mutante.py:1268-1306`.

## Análise
- **Falha fechada na forma inválida:** `trocas` (`bin/forge-mutante:409-417`) devolve `[]` para lista de tamanho diferente, fora de 2..MAXIMO_DE_TROCAS ou par que não é texto; com `[]`, `por_que_nao_cobre` (`:609-617`) devolve `""` (não cobre) e `casa` (`:646-654`) devolve False. Nenhum formato malformado passa a cobrir; antes, a forma em lista quebrava com AttributeError (a catraca caía).
- **"Alguma troca cobre" não abre isca:** cobrir por um par só e matar pelo outro é barrado na execução: o mutante de várias trocas que morre roda cada par sozinho e vira inválido se algum par não sobrevive (`bin/forge-mutante:1014-1017`, `par_que_nao_sobrevive` em `:1022-1036`). A cobertura continua "declarado, não provado" até a execução (teste `test_analise_com_mutante_em_lista_sem_desdobrar_cobre_a_guarda`).
- **Fachada:** o par que cobre e não muda o `ast` segue em ValueError (`:650-652`), com teste na forma em lista (`tests/test_forge_mutante.py:1287-1288`).
- **Outro arquivo:** a checagem `m["arquivo"] != arquivo` subiu para `por_que_nao_cobre` e está repetida em `casa`; os dois caminhos têm mutante (spec do item M1; guarda-sem-mutante-4 M28; v047-mutante-diagnostico MD8, reescritos para o texto novo sem perder a guarda).
- Sem entrada externa nova, sem rede, sem segredo, sem escrita fora do diretório de trabalho do mutante.

## Provas
- `python3 -m unittest tests.test_forge_mutante.Cobertura` no head: `Ran 44 tests ... OK`.
- CI do head 3809089f: todos os checks exigidos verdes (suíte 10/10, bateria, catraca e catraca conferência, instalação); só `bateria (espera parecer)` pendente, que aguarda este parecer.
- `forge-mutante tests/mutantes/v048-mutante-trocas-lista.json`: **não rodou** localmente; a carga ficou >= 4 nas 20 leituras de 60 s (última: 6.64), conforme a espera de carga do brief. A execução da catraca no CI do head passou.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Diff sem segredo nem dependência nova; varreduras de segredo e de dependências não se aplicam ao delta.
