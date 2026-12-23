---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-busca-parcial
commit: c66b9daab66f7e6bb392db9f7a462a13228180df
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049, testes da busca parcial (E1.3372, PR 1663)

## Achados
- A1 (recomendado) bin/forge_dono.py:755 · O ramo dos outros pedidos só é testado com `UnicodeDecodeError`: tirar o `OSError` do `except` deixa verdes os 19 testes de `BuscaAntesDePerguntar`. Lacuna anterior a este diff; falta um caso de `OSError` e o mutante dele.

## Parecer
Aprovado. O diff tem 3 arquivos e 55 linhas acrescentadas, nenhuma removida e nenhum código de produção.

- **Ramos de falha:** o quadro (`bin/forge_dono.py:749`) e as ordens (`bin/forge_dono.py:759`, com `OSError` e `ImportError`) ganharam teste. Cada um compara a lista inteira de avisos com o de busca parcial e confere que uma pergunta já respondida ainda bloqueia. O terceiro ramo, dos outros pedidos (`bin/forge_dono.py:755`), já tinha o seu teste, com a lacuna do A1.
- **Mutantes:** os 3 de `tests/mutantes/v049-teste-busca-parcial.json` morreram no job de mutação do CI do PR (job 157845275374): o aviso do quadro (`bin/forge_dono.py:750`), o aviso das ordens (`bin/forge_dono.py:760`) e o `ImportError` no `except` das ordens (`bin/forge_dono.py:759`).
- **Asserções:** nenhuma saiu nem afrouxou; o diff não tem linha removida.
- **Execução local:** só a classe `BuscaAntesDePerguntar`, 19 testes verdes no commit revisado. O A1 foi provado numa cópia temporária, fora da branch.

Prova do CI, lida em `gh pr checks 1663`; pendente só o check que espera este parecer.

- ci: c66b9daab66f7e6bb392db9f7a462a13228180df verde
