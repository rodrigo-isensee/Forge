---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-salvar-com-git-rm
commit: e3d8bdc1f926d6fed8ad3b254d370081a8ccda0f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, o hook `salvar` com arquivo removido ou renomeado (E900.142, PR 1752)

## Achados

- A1 (recomendado) hooks/salvar.py:163 · arquivo removido cujo nome vira pasta com arquivo já no índice: o `commit --only` ainda sai com 128 e nada é salvo, igual antes e depois (reproduzido com os mesmos comandos git). O fragmento diz "não impede mais" sem essa exceção; cobrir ou declarar o limite.

## Parecer
Aprovado, sem bloqueante.

afrouxamento real: não. O escopo, a leitura literal dos nomes e a proteção dos repositórios aninhados não mudam, e o caminho que existe no disco segue passando pelo `add`, com as recusas dele. Muda um resultado: pasta trocada por link, sem arquivo de mesmo nome do outro lado, antes parava no `add` e agora grava a remoção. É o registro correto, e nada de fora da cópia entra no commit (reproduzido).

**O filtro está no lugar certo?** Sim. Fica no `salvar`, depois de `fora_dos_aninhados`, que segue respondendo só sobre os aninhados e tem teste próprio com caminhos que não existem no disco. É uma condição na lista que já existia, sem função nem comando novo. O `diff` e o `commit --only` seguem com a lista toda, e é por eles que a remoção é vista e gravada. O comentário explica por que `lexists` e por que o `add` continua, o que o código sozinho não diz.

**Os cinco mutantes caem pelo motivo certo?** Sim, por leitura dos testes, com o job de mutação do CI verde no head. Não os rodei aqui, por ordem.
- Sem o filtro: o `add` sai com 128 no arquivo removido, e o teste acusa que nada foi salvo.
- `exists` no lugar de `lexists`: cai só no caso do link quebrado, que deixaria de passar pelo `add`; o caso do arquivo comum segue recusado.
- Filtro sempre falso: cai já no caso do arquivo comum, porque nada passa pelo `add`. O teste é o mesmo do anterior, mas os dois casos são subtestes separados, e cada mutante cai por si.
- `add` sem caminho: o que é de fora do escopo iria ao índice, e a conferência do `git status` acusa.
- `commit` com a lista filtrada: a remoção ficaria fora do commit, e a comparação das situações acusa.

**O caso comum segue igual?** Sim. Sem remoção, a lista do `add` é a mesma. Comparei a sequência de comandos com e sem o filtro em repositórios de brinquedo: arquivo mudado, link quebrado, arquivo tirado só do índice e arquivo apagado sem o git dão o mesmo commit e o mesmo estado final.

**O PR e o fragmento dizem o que o código faz?** Sim, com a exceção do A1. O PR traz medida, critério de reversão e o que não verificou, e não descreve caminho de ataque.

**Testes:** `python3 -m unittest tests.test_salvar_git_neutro`, 19 testes, OK. `forge-mutante --conferir` com o Base-sha: o trecho de cada spec do diff está no lugar.

- ci: e3d8bdc1f926d6fed8ad3b254d370081a8ccda0f verde
