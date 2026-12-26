---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-salvar-nome-que-trava
commit: 626ff89b1a52aa1d0aac398f1f4a198c302e196f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052 E900.241, PR 1767 (código da E900.213)

## Achados
- A1 (recomendado) hooks/salvar.py:187 · a lista filtrada reusa o nome `arquivos`; por isso o mutante do `commit` precisa de duas trocas e de `locals()`, e o filtro no `diff` (linha 195) ficou sem mutante declarado, embora um teste o prove. Com um nome próprio para a filtrada, uma troca direta por linha basta.

## Sondas

## Parecer
**Aprovado.** Afrouxamento real: não.

- ci: 626ff89b1a52aa1d0aac398f1f4a198c302e196f verde

As duas specs de mutação estão verdes no mesmo run. A mutação foi lida no CI; aqui rodaram só `tests.test_salvar_git_neutro` (27 testes, OK) e sondas em repositórios descartáveis.

**1. Escolha dos caminhos.** Certa e simples. A lista é filtrada uma vez, em `aceitos`, e a mesma lista vai ao `add`, ao `diff` e ao `commit`. Dez situações foram comparadas com a develop, com `s/b` mudado ao lado:

| Situação do outro arquivo | develop | head |
|---|---|---|
| removido, e o lugar virou pasta com solto, vazia ou só com ignorado | erro, nada salvo | resto salvo, remoção segue preparada |
| igual, com o arquivo de dentro já preparado | erro, nada salvo | remoção, arquivo novo e resto no commit |
| ignorado retirado do índice (arquivo ou link) | erro, nada salvo | resto salvo, retirada segue preparada |
| ignorado retirado, e o resto igual ao último commit | erro | nenhum commit, com a linha no log |
| ignorado posto à força no índice, `git rm` simples, arquivo apagado | salvo | salvo, com os mesmos arquivos no commit |

Em nenhuma delas o head deixou de salvar algo que a develop salvava.

**2. Tempo e erro do git.** O índice segue lido uma vez só. A pergunta dos ignorados é uma chamada a mais, só com candidato, e divide o mesmo prazo de 50 s dos outros comandos. Saída diferente de 0 vira erro no `erros.log`, sem commit e sem bloquear a sessão, como antes. Nas sondas, o `salvar` levou menos de 0,1 s.

**3. Mutantes.** Cada condição nova tem o seu. O par que usa `locals()` prova a guarda: com as duas trocas, o `add` recebe a lista filtrada e o `commit` a inteira, e o teste declarado cai por asserção, porque os ignorados voltam ao commit. Cada troca sozinha manteve o resultado do head nas dez situações. O par mais direto depende de mudar o código (A1). O filtro no `diff` não tem mutante declarado, mas foi provado aqui: sem ele, `test_de_fora_e_resto_igual_ao_ultimo_commit` falha.

**4. Teste com o `ls-files -o` falso.** Prova o mesmo, e melhor. Na primeira metade a chamada a mais agora vai ao git real e cai na asserção da lista de chamadas, em vez de parar num erro fabricado. Na segunda metade o erro 128 segue exigido, e a contagem de commits confirma que nada foi gravado depois dele. Nenhum teste existente mudou de asserção.

**5. Corpo do PR.** Confere com o diff: 46 linhas no hook, oito testes novos, vinte e um mutantes. Com o hook da develop, exatamente seis dos testes novos falham, como o corpo diz. Os limites que ficam estão declarados lá.

**Afrouxamento.** Não há. Nenhuma recusa foi retirada: o caminho atrás de link segue recusado pelo `add`, o escopo e a leitura literal dos nomes são os mesmos, e o que fica de fora passa a ser contado no `salvar.log`.
