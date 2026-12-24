---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-git-neutro
commit: 955915b6b086a5f45dd8e0898e5d8702a675fdb8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-fechar-git-neutro (E1.3917, PR 1721)

Revalidação pelo delta `8c0eb0ad..955915b6`: `bin/forge-fechar`, os testes, uma spec de mutação e o fragmento do changelog.

## Parecer
**Aprovado.** O bloqueante da rodada anterior fechou e o delta não traz achado novo.

## Achados anteriores
- **A1, fechado** (`bin/forge-fechar:169` e `:198`): qualquer chave da seção de ganchos na config da cópia, também a que vem de arquivo incluído, recusa push, commit e merge. Repeti a sonda da rodada anterior com três chaves: o commit sai com 128 e não é criado, e a conferência do push recusa. O gancho da config do usuário segue aceito. Há teste do ramo de falha e mutantes declarados.
- **A2 e A3, recomendados:** fora desta entrega por decisão técnica registrada no pedido; foram às ideias. Não bloqueiam.

## Respostas às perguntas do brief
- **A recusa vem antes de qualquer efeito?** Sim. A conferência do envio roda antes do passo 1 (`bin/forge-fechar:650`), depois só da busca da `origin/develop`, e de novo antes de cada push, commit e merge. Leitura que falha também recusa.
- **A mensagem diz como corrigir?** Sim. Segui o comando impresso no caso da chave em arquivo incluído: ele aponta o arquivo certo e, tirada a chave, o commit passa.
- **Afrouxamento real: não.** O delta só acrescenta uma recusa e limita o envio às referências pedidas. A leitura repetida virou uma função só, com a mesma recusa em caso de falha. Nenhum portão, check ou gancho sai.
- **Tamanho:** 150 linhas de código (`bin/forge-fechar` 119 mais 29, `bin/forge-testes` 1 mais 1), no teto e sem passar dele.

O dono aceitou o risco que resta no `forge-fechar`, com o aviso de usá-lo só em pasta de confiança; o aviso está no cabeçalho do script e no changelog.

Suíte: CI do head verde, com as 10 partes e as 7 specs de mutação. Aqui, com git 2.53.0, `tests.test_fechar_git_neutro`: 46 testes OK; `shellcheck -S warning bin/forge-fechar` sem achado. Os ganchos por config só rodam em git mais novo que o desta máquina: nessa versão, a prova é a do CI.
- ci: 955915b6b086a5f45dd8e0898e5d8702a675fdb8 verde
