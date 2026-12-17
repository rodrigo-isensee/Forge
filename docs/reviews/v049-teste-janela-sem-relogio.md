---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-janela-sem-relogio
commit: 75fb74d002d5e5657fc04b418cdb14557ea80131
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049 (E1.2462, PR 1552)

## Achados

- A1 (recomendado) tests/test_cobertura_por_operando.py:363 · a catraca (conferência) conta a queda de 2 asserções (R-CONFORMIDADE); o PR diz "sem afrouxamento real", mas o merge pede o rótulo afrouxa-regra, que é do dono (R-DECISAO), e o título não traz o destaque. Sugestão: destacar no título e pedir o rótulo pelo Jarvis.

## Sondas

## Parecer
Aprovado. Escopo (E1.2462): o diff contra a base `dac4e3ba` tira só os 2 `assertLess(time.monotonic() - inicio, 20)`, as 2 linhas `inicio = time.monotonic()` e o `import time` de `tests/test_cobertura_por_operando.py`, mais o fragmento `changelog.d/v049-teste-janela-sem-relogio.md`. Nenhum outro uso de `time` sobra no arquivo; sem código de produção, sem guarda mudada, sem mutante a declarar.

A contagem segue provando o limite, reproduzido nesta revisão com os 2 testes (`python3 -I -m unittest discover -s tests -p test_cobertura_por_operando.py`, ambiente limpo):
- head: 2 testes OK em 3,8 s;
- cache desligado (`bin/forge-mutante:746`, `if pares not in cache:` trocado por `if True:`): `test_parse_do_mutado_uma_vez_por_troca_em_condicao_de_muitos_operandos` cai com `128 not less than or equal to 64`;
- janela desligada (`bin/forge-mutante:778`, o pareamento por posição trocado por `par[id(f)] = None`): `test_janela_limita_a_comparacao_de_filhos` cai com `639809 not less than or equal to 20248`.

O teto de relógio era a asserção frágil (derrubou o CI do PR 1547 duas vezes); a contagem de chamadas é determinística e pega os dois defeitos que o relógio pegava. A1 não bloqueia: o merge depende do rótulo do dono, não de ajuste no código.

CI do head, `gh pr checks 1552` no `75fb74d0`: suíte 10/10, bateria (passos, verificações longas, python 3.14, suíte verde), instalação, mutação (lista e specs do diff), teto de pulados e árvore provada verdes; `catraca (conferência)` e `catraca` vermelhos só pela queda de asserções de A1, e `bateria (espera parecer)` pendente, ambos fora da prova (G3).

- ci: 75fb74d002d5e5657fc04b418cdb14557ea80131 verde
