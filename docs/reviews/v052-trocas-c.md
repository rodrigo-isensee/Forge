---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-trocas-c
commit: 29cbaa2b86e6e0a76fd0f50d83b34e5cba8a2373
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, E900.827 (PR 1966)

## Parecer
Aprovado, sem achados. As 47 trocas acusam o trecho que sumiu, e os testes provam o mesmo que provavam.

## A conta, refeita
Script próprio contra a base 452dacc90991d94bc382e593d6355266ce1d77e5:
- **Árvore sintática:** desfeita a conversão e tirado o `import` do apoio, os 13 módulos são iguais aos da base, um a um. São 47 chamadas a `trocar`, com os mesmos textos e o mesmo limite de vezes. Nenhuma asserção mudou.
- **Comentários:** iguais aos da base, fora o do `import` novo.
- **Nome:** `tests/test_doutor.py` já tinha um método `trocar`, sempre chamado por `self.`; não encobre a função importada.
- **Specs de mutantes:** nenhuma cita um dos 13 módulos, então nenhuma ficou com texto velho.

## O que pode calar o apoio
- Nenhuma chamada está dentro de `try`, `assertRaises` ou `suppress`.
- Uma está num teste `expectedFailure` de `tests/evals/test_erros_por_papel.py`, como o PR avisa. Não piora: sem o trecho, o brief sairia igual ao original e o teste já falharia como esperado.

## O que ficou no `str.replace`
São 53 usos, contados pelo script. A classificação do PR se sustenta na amostra lida, sem provocar a falta do trecho:
- **Oito com guarda ao lado:** lidos todos; cinco `assertNotEqual` e um `assertIn` em `tests/test_suite_partes.py`, um `assert` e um `assertIn` em `tests/test_hooks.py`.
- **Cinco em que o trecho falta em parte da lista:** lidos todos. Em `tests/test_hook_releitura_aspas.py`, o teste vizinho já separa os modelos sem a marca; em `tests/test_ci_workflow.py`, a lista de jobs mistura nomes com e sem a versão.
- **Quarenta que não montam variante:** lidos em parte. São limpeza antes de conferir, preenchimento de marca ou caminho e tradução de expressão.

## A develop de agora
Com 8b7f3646e20b671f91674719b06eec331c6732d7 (PRs 1958, 1959 e 1962 dentro), a junção de ensaio sai sem conflito e sem arquivo em comum. Na árvore somada, os dois módulos que importam os convertidos pelos outros lotes passam: `tests/test_selo_desenho_existente.py` (importa `test_selo_e_entrega`) e `tests/evals/test_erros_por_papel.py` (importa `evals.test_regressao_forma`).

O CI deste head não tem essa develop, que também mudou `bin/forge-check`, `bin/forge-fechar` e `bin/forge-abrir-pr`. O CI da junção precisa provar a suíte inteira com os três lotes dentro, em especial os módulos deste PR que exercitam esses programas: `tests/test_criterios.py`, `tests/test_selo_desenho_existente.py`, `tests/test_fechar_rotulo_negado.py` e `tests/evals/test_erros_por_papel.py`.

## Provas
- **Na árvore somada:** `tests/test_selo_desenho_existente.py` 18 OK; `tests/evals/test_erros_por_papel.py` 26 OK, com 3 falhas esperadas.
- **No head revisado:** `tests/test_criterios.py` 10 OK. A suíte e a mutação são as do CI.

afrouxamento real: não. Nenhuma asserção, valor esperado ou caso saiu; a única diferença de comportamento é o teste falhar quando o trecho não existe ou é vazio.

- ci: 29cbaa2b86e6e0a76fd0f50d83b34e5cba8a2373 verde
