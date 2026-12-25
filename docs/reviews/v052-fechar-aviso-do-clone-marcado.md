---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-aviso-do-clone-marcado
commit: 9742c55ef0069d7e729c8f0a6746a5b603123cdd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, aviso do clone marcado (E900.250, PR 1773)

## O que foi conferido
- **O motivo não passa de um clone ao seguinte.** `limpar_clones` declara `marcado` local e o zera a cada volta, na mesma linha do `ancestral`, antes de `preso_na_copia`. `indice_sem_marca` roda no mesmo shell (o laço lê de substituição de processo, sem pipe), então o valor chega a quem chama. O teste com um clone marcado seguido de um mudado cobre a ordem que vazaria.
- **A decisão de ficar ou apagar é a mesma da develop.** A condição do `if`, o `rm` e os retornos de `indice_sem_marca` não mudaram; entraram só uma atribuição, a pasta no aviso e a escolha do texto pendente. O outro caminho que usa `preso_na_copia` (`limpar_antigos`) não lê `marcado`.
- **Os testes antigos não perderam força.** Os que trocaram `fica` por `fica_marcado` mantêm o código de saída 3, a pasta presente, `clone=pendente` e a ausência de `rm -rf`. O `status` esperado virou o `ls-files -v` com a pasta, e o novo asserto ainda recusa o `status` e confere o aviso no stderr.
- **O corpo do PR confere com o diff**, inclusive no índice ilegível, no escape com `%q` e no limite declarado do PR fechado sem merge.
- **Simplicidade.** Um comportamento, +10/-5 linhas de código, sem função nova. Os 6 mutantes declarados cobrem a atribuição, o zerar por volta, a escolha do comando nos dois sentidos e a pasta nos dois textos.

Clone com marca e também com stash ou commit não enviado recebe o `ls-files` primeiro; o aviso geral segue citando os outros motivos, e o clone continua preso até tudo se resolver.

Afrouxamento real: não. Nenhum clone que ficava passa a ser apagado, e nenhuma recusa saiu.

## Provas
- `python3 -m unittest tests.test_fechar_limpar_clone`: 36 testes, OK.
- Mutação da spec do diff: verde no CI do PR.

## Parecer
Aprovado, sem achados.

- ci: 9742c55ef0069d7e729c8f0a6746a5b603123cdd verde
