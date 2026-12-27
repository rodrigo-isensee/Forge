---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-sai-do-rascunho
commit: 04c9b2531d8c46974f0981aec908be8860b4ff2a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v052, E900.514 (PR 1807, só o hook)

Aprovado, sem achados. O hook é o mesmo já aprovado, o script é o da develop, e a divisão pedida no parecer anterior foi feita.

- ci: 04c9b2531d8c46974f0981aec908be8860b4ff2a verde

## O que mudou desde o commit aprovado
Delta lido: `236018f77..04c9b2531`, por `forge-check parecer delta`, inteiro. Entre `236018f77` e `0bafab7ab488` só há pareceres.

| Parte | Comparação | Resultado |
|---|---|---|
| `hooks/` inteira, `docs/hooks.md`, `tests/test_hooks.py` e `tests/test_hook_promocao_sai_do_rascunho.py` | com `0bafab7ab488` | idênticos, pelo objeto do git |
| `scripts/promover-homolog.py` e `tests/test_promover_homolog.py` | com a develop `0b8d1cae4` | idênticos; fora do diff do PR |
| Mutantes do hook | com `0bafab7ab488` | os mesmos 40: 35 de `hooks/parecer.py`, 4 de `hooks/_comum.py` e 1 de `hooks/hooks.json` |
| Mutantes do script | com `0bafab7ab488` | os 26 saíram daqui; a develop já os tem, em `v052-promocao-script-recusa*.json`, com mais 2 |
| Changelog | com `0bafab7ab488` | saiu só a frase do script, que o PR 1827 já traz |

Nenhum teste nem mutante do hook saiu.

## Achado anterior
| Achado de `236018f77` | Estado | Prova |
|---|---|---|
| A1, dividir em dois PRs | fechado | O script entrou pelo PR 1827. Aqui ficam 139 linhas de código (`hooks/parecer.py` 123, `hooks/_comum.py` 14, `hooks/hooks.json` 2), dentro do teto de 150, sem exceção. |

A pendência do corpo do PR, sobre o rótulo, também está corrigida.

## O agente ganha algo além do mandado?
**Não.** O único comando que passa a ser aceito é o `gh pr ready promocao/<versão>`, com a conferência aprovada e o PR de base homolog. É afrouxamento, declarado no título e no corpo, pela ordem do dono de 25/12, 22:14.

Comparei o hook da develop com o deste PR em 21 casos, no repositório de brinquedo e com `gh` falso. Só esse comando mudou de resultado. Seguem iguais:

- o merge da promoção, em todas as formas testadas, inclusive na mesma linha do `ready`: recusado;
- o merge para a main: recusado;
- as outras branches, o PR só por número e a abertura de PR fora do rascunho: como na develop;
- o PR da promoção com base main ou develop: o `ready` segue recusado.

## Provas
- `tests.test_hook_promocao_sai_do_rascunho`: 31 testes, `OK`, na cópia de revisão.
- CI do commit revisado, lido pelos check-runs: suíte, `bateria (python 3.14)`, instalação e mutação das quatro specs do diff em sucesso. A `catraca` falhou uma vez e passou nas duas execuções seguintes.
- O `gh` real não foi exercitado nesse comando.
