---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-projeto-com-filtro
commit: 380bc76ed55f1e5610c1d667758a4df189a53bfc
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, PR 1776 (E900.280, parecer da E900.276)

O brief pedia o head a3ac2142. Durante a leitura entrou o 380bc76e, que muda só um teste; o parecer vale para ele. No a3ac2142 a mutação do CI estava vermelha: o mutante que tira a saída antecipada de `bin/forge_versoes.py:559` sobrevivia. Reproduzi a sobrevivência à mão; com o teste novo, ele cai.

## Achados
- A1 (recomendado) bin/forge-atualizar:82 · Com só a data mudada num arquivo por filtro, a mensagem oferece salvar, guardar ou `forge desfazer`, e nenhum serve: a árvore está limpa. O que resolve, rodar `git status` e repetir, está só no changelog. Dizer isso na mensagem quando o projeto tem filtro próprio.

## Parecer
Aprovado, com uma recomendação que não segura a entrega.

afrouxamento real: não. Contra a develop, só deixa de ser recusado o arquivo que passa por filtro do projeto e tem horários, inode e tamanho iguais aos do índice, ou seja, o que ninguém tocou. Nenhuma regra protegida, teste ou mutante saiu, e o filtro do projeto segue sem rodar na conferência.

### As perguntas do brief
**1. O defeito está fechado nos dois comandos, com teste que falha sem o conserto?** Sim. Em sonda própria, 10 worktrees novas e limpas, com filtro na config do projeto, em `forge-upgrade --simular` e em `mudancas_nao_salvas` do `forge-atualizar`:

| Versão | `forge-upgrade` | `forge-atualizar` |
|---|---|---|
| main | aceita 10 de 10 | lista vazia |
| develop (d4b56179) | recusa 10 de 10 | lista o arquivo limpo |
| este PR | aceita 10 de 10 | lista vazia |

O mutante que devolve a conferência antiga (`bin/forge_versoes.py:597`) cai no CI, no teste do arquivo recém-gravado, que confere os dois comandos.

**2. O que devia ser recusado segue recusado?** Sim, nos dois comandos, com o mesmo resultado da develop:
- editado com outro tamanho; editado com o mesmo tamanho e a data devolvida;
- trocado por outro arquivo do mesmo tamanho e data;
- apagado; só com o modo mudado; novo;
- editado e no índice, sem commit; o mesmo depois do `git reset`;
- editado logo depois do `git add`: 61 recusas em 61.

Submódulo em outro commit e estado que não se lê também param, pelos testes do diff. Se o formato da saída do git mudar, nada casa e o arquivo segue recusado.

**3. Com o limite "só a data mudada segue recusado", o defeito deixa de barrar a versão?** Sim. O que barrava era a recusa do projeto limpo recém-criado, que se repetia a cada abertura porque a worktree nasce nova. Isso acabou. O que sobra ainda difere da main, que aceita:
- acontece quando a data muda sem o conteúdo mudar, ou quando a pasta inteira é copiada;
- falha para o lado seguro, não se repete sozinho e some com um `git status` (conferido);
- está dito no changelog, que chega às notas da versão, e no corpo do PR.

Sem rodar o filtro, a leitura não tem como separar esse caso de uma troca do mesmo tamanho; recusar é a escolha certa. O A1 trata só da mensagem.

**4. Há afrouxamento real?** Não, pelo motivo acima. O limite do relógio que o corpo do PR declara exige a segunda gravação no mesmo instante da que o git registrou; não o reproduzi.

### Código
- Um comportamento só, 37 linhas a mais num arquivo, no ponto que os dois comandos já compartilham.
- A folga vale só para ` M` fora de submódulo. A lista de filtros sai das opções que a própria leitura esvazia, sem uma segunda fonte.
- `forge-mutante --cobertura` dá as condições mudadas como cobertas.
- O corpo do PR ainda diz que os mutantes não foram rodados; o CI os rodou, verdes, neste head.

### Testes e CI
- ci: 380bc76ed55f1e5610c1d667758a4df189a53bfc verde

Suíte 10/10, as duas listas de mutação, instalação e catraca em pass. À mão, só `tests.test_atualizar_git_neutro`: 35 testes, OK. Não rodei a abertura automática inteira nem o `forge atualizar` de ponta a ponta.
