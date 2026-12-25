---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-clone-indice-cego
commit: eba8ed232c6a65c9bd51796b03c607741620cf79
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, limpeza de clones e marca no índice (PR 1759, E900.194)

## Achados
- A2 (recomendado) tests/mutantes/v052-fechar-clone-indice-cego.json:36 · A descrição do PR ficou atrás do delta: ainda fala em três mutantes e lista como sem mutante próprio as linhas que agora têm. Acertar o texto do PR antes do merge; não pede commit.

## Parecer
Aprovado. Afrouxamento real: não. Comparada com a `develop`, a limpeza só ganha um motivo para deixar o clone; nenhum caso que ficava passa a sair.

### Revalidação do delta (cabb79f12 a eba8ed232)
Delta lido: `forge-check parecer delta` e a lista de arquivos do intervalo. Fora os pareceres, só mudou `tests/mutantes/v052-fechar-clone-indice-cego.json`, com quatro mutantes a mais; `bin/forge-fechar` e os testes são os mesmos. O recomendado da 1.ª rodada (linhas 1015 e 1032 sem mutante declarado) está fechado.

As quatro trocas caem em linhas que o diff do item criou, mudam o comportamento e apontam o teste que as reprova:
- **Linha 1015, sem a chamada da conferência:** o clone marcado sairia; `test_marca_no_indice_fica` reprova.
- **Linha 1032, sem a checagem da sentinela:** a leitura completa também acabaria em recusa e o clone limpo ficaria; `test_nome_com_quebra_de_linha_sem_marca_sai` reprova.
- **Linha 1039, a recusa vira sucesso:** marca ou falha de leitura deixaria o clone sair; `test_marca_no_indice_fica` reprova.
- **Linha 1037, a quebra de linha vira separador:** os pedaços do nome passariam por entrada marcada e o clone limpo ficaria; `test_nome_com_quebra_de_linha_sem_marca_sai` reprova.

O job de mutação desta spec passou neste head. `forge-mutante --conferir` acha os trechos no lugar e `--cobertura` não aponta linha sem mutante.

### Primeira rodada (cabb79f12), que segue valendo para o código
1. **A guarda vale para as duas limpezas.** `limpar_clones` e `limpar_antigos` decidem por `preso_na_copia`, que chama `mudanca_na_copia`, onde a guarda entrou. A leitura do índice vem depois do `status` sem erro. Marca ou falha do `ls-files` deixa o clone, porque só a sentinela, impressa após o sucesso do comando, libera. O aviso é verdadeiro: dá os dois motivos possíveis, sem dizer qual foi, e aponta o comando que os separa. Há teste das marcas nas duas limpezas; o da falha de leitura passa só pela limpeza da branch, e a função é a mesma.
2. **O mutante do erro do `ls-files` prova a guarda.** Com a troca, a sentinela sai mesmo com o comando em erro. O `git` falso do teste imprime a lista inteira, sem marca, e só então falha: o clone seria apagado e `test_indice_que_nao_se_le_fica` reprovaria.
3. **Os mutantes antigos da função seguem válidos, pela leitura.** O trecho do que troca o retorno da sentinela do `status` (`tests/mutantes/v049-limpar-poupa-ignorado.json`) e o do que solta essa sentinela com o `status` em erro (`tests/mutantes/v049-limpar-poupa-ignorado-2.json`) aparecem uma vez cada no arquivo. O primeiro prenderia o clone limpo; o segundo apagaria o clone, porque o índice do caso não tem marca. Os testes citados neles reprovariam. Não rodaram neste PR.
4. **A descrição batia com o diff daquela rodada**, com o custo aceito (clone marcado sem mudança passa a ficar) e o que não rodou declarados. No head novo, falta atualizar a parte dos mutantes (A2).

Conferido na 1.ª rodada: `tests.test_fechar_limpar_clone`, 34 testes verdes; `shellcheck` sem achado. São 16 linhas de código, dentro do teto por item.

- ci: eba8ed232c6a65c9bd51796b03c607741620cf79 verde
