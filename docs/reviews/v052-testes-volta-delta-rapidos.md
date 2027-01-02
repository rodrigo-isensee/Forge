---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-volta-delta-rapidos
commit: db2c5ac18dd72c3c10cc8ce3ab10c04af9993f86
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: PR 2088, testes da volta por delta num fork (E900.1709, E900.1771)

## Achados
- A4 (recomendado) tests/apoio_forge_check_fork.py:34 · `_PROPRIAS` usa o caminho resolvido: módulo de tests/ importado por caminho com link simbólico não casa com o prefixo e segue no filho (reproduzido). Comparar também com a origem resolvida. Não ocorre no CI nem com a pasta corrente como raiz
- A5 (recomendado) changelog.d/v052-testes-volta-delta-rapidos.md:2 · diz "bem menos tempo"; o medido é 27% menos CPU dos processos filhos, e o CI não confirma nem nega o ganho de tempo. Trocar pelo número medido

## Sondas
- S4 · tests/catraca.py --base aafe24463 no head db2c5ac18 · espera: rc=0 · obtido: rc=0, sem rótulo no PR
- S5 · script com `weakref.finalize` vivo no fim, processo novo e fork · espera: 0 pastas sobrando nos dois · obtido: 0 e 0
- S6 · script com `atexit` que levanta exceção, com dois registros e com saída 3 · espera: mesmo código, saída e última linha de erro nos dois · obtido: iguais nos três casos
- S7 · as 266 chamadas de `test_volta_por_delta` em processo novo e no fork, do mesmo estado em disco · espera: 0 diferenças · obtido: 0 diferenças, 118 testes, 0 falhas
- S8 · pai com o apoio importado por caminho com link simbólico; o filho lista os módulos do repositório · espera: nenhum · obtido: 2 módulos de tests/; pelo caminho real, nenhum

## Parecer
Aprovado. Revalidação por delta: li `b1283171379e0b7ff0d1dafbbfac9002d5d59107..db2c5ac18dd72c3c10cc8ce3ab10c04af9993f86`, 3 commits e 5 arquivos.

- ci: db2c5ac18dd72c3c10cc8ce3ab10c04af9993f86 verde

Fora `bateria (espera parecer)` e `pareceres`, que esperam os pareceres, todos os checks concluídos estão verdes.

**Achados da rodada anterior.**
- A1, bloqueante: resolvido. O caso `volta` voltou à lista `casos`, com a asserção do fork no laço e a de que nenhum `subprocess.run` ocorre (S4); os 2 testes da classe passam.
- A2: resolvido. O filho roda o `atexit` e o `weakref.finalize` do script antes do `os._exit` (S5, S6).
- A3: resolvido. A tabela e o corte 4 descrevem o fork, com o ganho medido e o limite da medida.

**Limpeza do filho.** O que o pai registrou em `atexit` e em `weakref.finalize` é descartado no filho, e o que o script registra roda na ordem do processo novo. O código usa nomes internos da biblioteca padrão (`atexit._clear`, `atexit._run_exitfuncs`, `finalize._registry`): funcionam no Python 3.12 do CI e no 3.14 local, e os mutantes AP10 a AP13 os cobrem.

**O que o filho deixa de herdar.** Módulos do repositório, `sys.path`, ambiente, `argv`, `__main__` e a pasta temporária guardada. Seguem herdados, e a docstring diz os dois primeiros: troca feita pelo pai na biblioteca padrão, arquivo aberto que o script não fecha (o conteúdo não é descarregado) e a semente de hash do pai, igual em todas as chamadas do mesmo processo de teste.

**Algum teste ficou mais fraco?** Não achei nenhum. As asserções de `test_volta_por_delta` não mudam, e o caso `volta` em `tests/test_suite_partes.py` ficou mais estrito. Nos módulos que usam `Repositorio`, as trocas que localizei por busca são quase todas em funções do módulo carregado pelo pai, que o filho não recebe; a que alcança a biblioteca padrão (`tests/test_estado_da_branch.py:167`) não envolve chamada pelo fork. Nesses módulos não repeti a comparação chamada a chamada: a prova é a suíte do CI.

**Mutação.** Não rodei. A prova das 21 specs antigas é do PR 2095, cujo head é o deste PR mais uma linha em branco em cada spec (conferi a diferença: 21 arquivos, todos em `tests/mutantes/`, 21 linhas). A conta registrada é de 132 mutantes, 132 mortos; a leitura mutante por mutante não é minha.

## Rodada anterior (E900.1709)
Commit `b1283171379e0b7ff0d1dafbbfac9002d5d59107`, 2027-01-01, reprovado. Texto mantido como estava.

### Achados da rodada anterior
- A1 (bloqueante) tests/test_suite_partes.py:1320 · o caso `volta` saiu da lista `casos` e o check `catraca (conferência)` está vermelho no head (R-CONFORMIDADE), sem rótulo nem título que o declare. Correção provada: devolver o caso à lista, com a asserção do fork no laço; a catraca passa a rc=0
- A2 (recomendado) tests/apoio_forge_check_fork.py:74 · `os._exit` pula o `weakref.finalize` do próprio script: a pasta do `Espelho` (bin/forge_git.py:253, viva em `GIT_ESPELHOS`) sai com o processo novo e sobra com o fork. Limpar no filho só o que ele registrou, ou dizer o limite na docstring
- A3 (recomendado) docs/engineering/testes-mais-lentos.md:31 · o texto ainda diz que o auxiliar de `test_volta_por_delta` usa o lançador com bytecode em cache; com este PR ele usa o fork

### Sondas da rodada anterior
- S1 · tests/catraca.py --base aafe24463 no head b12831713 · espera: rc=0 · obtido: rc=1, item babe1c25 ('volta') saiu da lista que alimenta teste em tests/test_suite_partes.py
- S2 · a mesma catraca com o caso `volta` de volta à lista `casos` e o fork conferido no laço · espera: rc=0 · obtido: rc=0, e os 2 testes da classe passam
- S3 · script com `weakref.finalize` vivo no fim, que apaga uma pasta temporária · espera: 0 pastas sobrando no fork, como no processo novo · obtido: processo novo 0, fork 1

### Parecer da rodada anterior
Reprovado por um bloqueante (A1), de correção pequena e já provada. O mecanismo do fork está correto para o que o módulo confere.

**Equivalência da chamada.** Comparei as duas formas em cada chamada de `test_volta_por_delta` que passa pelo apoio: processo novo (lançador) e fork, a partir do mesmo estado em disco, restaurado entre uma e outra. Foram 266 chamadas em 118 testes, com 0 diferenças em código de saída, saída e erros, e 0 falhas. Rodado em Python 3.14.

**O que vem do processo pai.** Ambiente, pasta, `argv`, `sys.path[0]`, `__main__`, `tempfile.tempdir` e os módulos de `bin/` e `hooks/` são trocados ou descartados no filho, e o teste do apoio cobre o ambiente, a pasta, a saída e a exceção. Ficam herdados a biblioteca padrão já carregada e o resto do `sys.path`; nenhuma das 266 chamadas mudou por isso. A limpeza de fim de processo é a diferença que achei (A2); não muda nenhuma asserção. A pasta nasce sob o `HOME` da chamada, que em `Repositorio` e `PqDeMerge` é temporário e sai com o teste. Não contei quantas sobram por chamada real.

**Quem herda `Repositorio`.** Os módulos que herdam ou usam a classe rodam na suíte do CI, e as 10 partes estão verdes no head (Python 3.12). A comparação chamada a chamada não foi feita neles: ali a cobertura é a das asserções de cada um.

**A troca em `tests/test_suite_partes.py`.** A exigência se mantém em substância: antes, o auxiliar tinha de usar o lançador; agora, tem de chamar o fork uma vez. O problema é a forma: fora da lista, a catraca conta o caso como perdido.

**Afrouxamento real:** nenhum que eu tenha achado nos testes do diff; as asserções de `test_volta_por_delta` não mudam. A mutação é do QA.

**Como corrigir A1.** Em `casos`, acrescentar `("volta", volta.Repositorio.check, (), None)`; no laço, trocar também `volta.rodar_forge_check` por um falso e, quando `inicio` é `None`, afirmar `fork.assert_called_once()`. Assim o PR dispensa o rótulo do dono.

**CI no head.** Verdes todos os concluídos, fora `catraca` e `catraca (conferência)`. O segundo não está entre os que esperam parecer ou rótulo, então não gravo a linha de prova do CI.
