---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-plano-barato
commit: 99de2af23030cb8cc284773d7ee61e1ea8ebd03f
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052 (o corte do plano mantém o teste barato que lê o arquivo mudado, E900.1580, PR 2070)

## Nenhum módulo sai do plano
Pela leitura, a mudança só soma: a função que monta o plano inteiro e a condição que decide o corte não mudaram, e os dois testes entram no corte depois de todos os outros. Só uma contagem diferente poderia tirar alguém, e ela dá o mesmo número.

Comparei a base (3fae0f1f) com este head pelo `--afetados --listar`, chamado no mesmo processo, sobre a árvore deste head:

| Medida | Resultado |
|---|---|
| Diffs de vários arquivos de PRs recentes da `develop` | 40, nenhum perde módulo |
| Diffs de 2 a 7 arquivos, sorteados | 27, nenhum perde módulo |
| Plano que cabia e passou a ser cortado | nenhum |
| Módulo ganho além dos dois deste PR | nenhum |
| Maior aumento num plano | 22 testes |
| Contagem velha contra a nova, em 608 módulos e 150 classes sorteadas | nenhuma diferença |

Limites da medida: o plano inteiro, cuja função o PR não muda, foi calculado uma vez e usado nas duas versões; os arquivos que os PRs apagaram ficaram de fora, e os 67 diffs caíram todos no corte. O diff de vários arquivos que cabe no limite está provado pelo teste `test_pelo_comando_o_plano_que_cabe_fica_igual_e_o_cortado_leva_os_dois`, num repositório de brinquedo.

## Os dois testes fora das vagas do limite: cabe
- **Coerência:** é a regra que o corte já usa para as varreduras, as classes que leem a fonte e o `test_ambiente_git`.
- **Custo fixo:** são no máximo 22 testes, qualquer que seja o tamanho do diff. Pela medida do autor, uns 6,5 s.
- **A alternativa é pior:** dentro das vagas, eles poderiam tirar do plano um módulo da regra do mapa, que é o que o PR não pode fazer.

O 1.097 do corpo vale para um arquivo por vez. Com vários, o maior plano que medi vai de 1.097 para 1.119, com o mesmo aumento de 22. O limite segue 1.000.

## A contagem guardada não fica velha
A chave é o texto inteiro do arquivo, lido do disco a cada contagem, e a memória acaba com o processo. Arquivo mudado é texto novo, e há teste disso. Erro de leitura do `ast` não fica guardado.

## Erro engolido, como no PR 2063: não há caso igual
Há dois `except` no caminho mudado:
- **Em `toca_invariante`,** o erro faz a classe entrar. Um defeito que caísse ali reprovaria as afirmações de que `solto.txt` não leva a classe, que usam configuração válida. Cada exceção da lista tem o seu mutante, e sem ela o erro sobe e o teste reprova.
- **Em `contar_testes`,** o erro conta zero, como antes. O teste da contagem afirma números exatos (3, 2 e 4), e zero o reprova.

## O M4 de `v049-afetados-varreduras.json` prova o mesmo
O mutante continua tirando só o filtro pela classe pedida, e o teste declarado é o mesmo. Sem o filtro, `test_reval_delta.Guarda` contaria os 10 testes do módulo, e não os 2 da classe. O check de mutação dessa spec está verde neste head.

## Clareza e reuso
Reusa `teste_do_indice` e `classes_de_fonte`, sem lista nova de arquivos: as chaves vêm do próprio `tests/config.json`. Os nomes dizem o que fazem, e a ajuda do comando acompanha a mudança.

## Conferido
- **Testes:** `tests.test_testes_plano_barato`, `tests.test_testes_tocados.VarredurasNoPlano` e `tests.test_forge_testes_corte_barato`, 29 verdes na minha cópia.
- **Mutação:** não executada aqui; a prova são os dois checks do CI, um por spec, verdes neste head.
- **CI do head, lido às 00:16:** 26 checks verdes, nenhum vermelho. Pendentes só `bateria (espera parecer)` e `pareceres`, que esperam os pareceres.
- **Não refeito:** os tempos e a medida dos 402 arquivos, que são do autor.

- ci: 99de2af23030cb8cc284773d7ee61e1ea8ebd03f verde

## Achados
- A1 (recomendado) tests/test_testes_plano_barato.py:122 · o teste exige exatamente 3 testes na `RegrasInviolaveis` real: quem somar um teste a essa classe reprova aqui sem ter errado. Troque por um teto folgado, que guarda o custo, ou tire a linha

## Parecer
afrouxamento real: não. O corte só ganha testes; o limite, a catraca, os hooks e os workflows não mudam, e o M4 segue provando a mesma guarda.

**Aprovado.** O A1 não devolve e vira cartão depois do merge.
