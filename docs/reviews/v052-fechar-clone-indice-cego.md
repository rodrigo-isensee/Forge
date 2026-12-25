---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-clone-indice-cego
commit: cabb79f12a1389872c464e2833fb747553c637e1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, limpeza de clones e marca no índice (PR 1759, E900.194)

## Achados
- A1 (recomendado) bin/forge-fechar:1015 · A linha que chama `indice_sem_marca` e a que exige a sentinela `ok` (linha 1032) não têm mutante declarado; pela leitura, os testes do diff já reprovam a retirada de cada uma. Declarar as duas na próxima mudança desta função.

## Parecer
Aprovado. Afrouxamento real: não. Comparada com a `develop`, a limpeza só ganha um motivo para deixar o clone; nenhum caso que ficava passa a sair.

1. **A guarda vale para as duas limpezas.** `limpar_clones` e `limpar_antigos` decidem por `preso_na_copia`, que chama `mudanca_na_copia`, onde a guarda entrou. A leitura do índice vem depois do `status` sem erro. Marca ou falha do `ls-files` deixa o clone, porque só a sentinela, impressa após o sucesso do comando, libera. O aviso é verdadeiro: dá os dois motivos possíveis, sem dizer qual foi, e aponta o comando que os separa. Há teste das marcas nas duas limpezas; o da falha de leitura passa só pela limpeza da branch, e a função é a mesma.
2. **O mutante novo do erro do `ls-files` prova a guarda.** Com a troca, a sentinela sai mesmo com o comando em erro. O `git` falso do teste imprime a lista inteira, sem marca, e só então falha: o clone seria apagado e `test_indice_que_nao_se_le_fica` reprovaria. O job de mutação do diff está verde neste head.
3. **As duas linhas sem mutante próprio não pedem volta.** Sem a chamada, o clone marcado sairia e `test_marca_no_indice_fica` reprovaria. Sem a checagem da sentinela, o clone limpo ficaria e os testes que esperam a saída dele reprovariam. Isto é leitura, não execução; fica o A1.
4. **Os mutantes antigos da função seguem válidos, pela leitura.** O trecho do que troca o retorno da sentinela do `status` (`tests/mutantes/v049-limpar-poupa-ignorado.json`) e o do que solta essa sentinela com o `status` em erro (`tests/mutantes/v049-limpar-poupa-ignorado-2.json`) aparecem uma vez cada no arquivo. O primeiro prenderia o clone limpo; o segundo apagaria o clone, porque o índice do caso não tem marca. Os testes citados neles reprovariam. Não rodaram neste PR.
5. **A descrição bate com o diff**, com o custo aceito (clone marcado sem mudança passa a ficar) e o que não rodou declarados.

Conferido: `tests.test_fechar_limpar_clone`, 34 testes verdes nesta cópia; `forge-mutante --conferir` com os trechos no lugar; `forge-mutante --cobertura` aponta só a linha 1015 sem mutante; `shellcheck` sem achado. São 16 linhas de código, dentro do teto por item.

- ci: cabb79f12a1389872c464e2833fb747553c637e1 verde
