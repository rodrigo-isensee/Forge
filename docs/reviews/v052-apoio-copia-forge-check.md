---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-apoio-copia-forge-check
commit: 3cfd35f9b0c8b012f40811e29ebe94e84aee1adf
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, E900.967 (PR 1988)

## Achados
- A1 (recomendado) tests/apoio_copia_forge_check.py:42 · `copias_avulsas` também não vê a cópia com argumento nomeado (`shutil.copy(src=...)`) nem o `cp` por `subprocess`, e a docstring só cita variável e parâmetro. Nenhum teste de hoje usa essas formas; basta dizê-las na docstring.
- A2 (recomendado) tests/test_conferente_estavel.py:16 · A linha virou `RAIZ =Path(...)`, sem o espaço depois do `=`. Só formato; não muda o comportamento.

## Parecer
Aprovado, sem bloqueante. As cópias do `bin/forge-check` nos testes passam por um apoio só, que leva todo `bin/forge_check_*.py`, e nenhum teste passou a provar menos.

## As 26 trocas
Script próprio, base 2f3d3289cb98e86fbebd967fcffc38f9522e83d3 contra o head:
- **Asserções e nomes:** nos 23 arquivos mudados, a lista de chamadas `assert*` e `fail*` e a de classes e funções são iguais às da base, na mesma ordem.
- **Conta:** 26 chamadas a `copiar_forge_check`. Na base, `copias_avulsas` acusa 30 cópias: 25 foram trocadas e 5 ficaram de propósito. A 26.ª é o `cache` do `tests/test_forge.py`, que recebe o conteúdo por variável: agora leva os módulos e depois grava o script do caso por cima.
- **Os outros módulos:** `forge_erros.py`, `forge_decisor.py` e os demais seguem na lista de cada teste; só o `forge-check` saiu dela.

## Quem exige a falta do módulo
A lista do autor confere: são sete, lidos um a um, e nenhum mudou.
- **Cinco pelo detector:** dois em `tests/test_forge.py` e um em cada de `tests/test_forge_medidas.py`, `tests/test_governanca.py` e `tests/test_voltas.py`. O detector acha só esses no head, e `EXIGEM_A_FALTA` tem os mesmos.
- **Dois pelo `rodar_copia`:** ambos em `tests/test_medidas_m14b.py`. O detector não os vê, e a docstring diz isso.

O passo do movimento precisa trocar a cópia dos sete. O apoio serve: os arquivos cuja falta eles exigem são `forge_fontes.py`, `forge_transcricao.py`, `forge_medidas.py`, `forge_governanca.py`, `forge_voltas.py`, `forge_corrigidos.py` e `tests/catraca.py`, e nenhum casa com `forge_check_*.py`.

## O teste que acusa a cópia nova
- **Pega as formas usadas hoje:** `copy`, `copy2` e `copyfile` pelo caminho ou pela constante, `write_*` do que foi lido do script e o laço que o lista. As 25 cópias que ele vê na base são dessas formas.
- **Não vê:** nome ou conteúdo por variável ou parâmetro, dito na docstring e no PR; e as duas formas do A1, não ditas.
- **Não passa vazio:** exige mais de 100 arquivos lidos, e a lista de exceções reprova quando um item dela deixa de copiar à mão.

## Provas
- `python3 -m unittest -q tests.test_apoio_copia_forge_check`: 5 testes, OK.
- A suíte e a mutação das duas specs são as do CI, verdes neste head. A simulação do módulo novo, descrita no PR, é do autor; não a refiz.

afrouxamento real: não. Nenhuma asserção, caso ou valor esperado saiu; o módulo que vai junto na cópia não é o que algum teste exige ausente, e entra um controle novo contra a cópia avulsa.

- ci: 3cfd35f9b0c8b012f40811e29ebe94e84aee1adf verde
