---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-hook-conta-por-leitura
commit: e9489b1bd35ed4190bf73f5ad470548a545fcdbb
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052 (E900.1873) · PR 2110, conta das linhas protegidas em cada leitura

## Achados
- A1 (recomendado) tests/test_hook_conta_por_leitura.py:79 · a igualdade entre `decisoes_do_lf` e o `linhas_de_decisao` do forge-check não tem teste que compare as duas funções; só a expressão da linha tem paridade testada. Comparar as duas no mesmo teste, para a mudança de uma acusar a outra.

## Parecer
Aprovado, sem bloqueante. afrouxamento real: não.

- Escopo: quatro arquivos (o hook, o teste, os mutantes e o fragmento), um comportamento só, 13 linhas novas de código no hook.
- Nenhuma recusa some: no Write, a conta nova só acrescenta um caminho de recusa antes da conta antiga, que segue igual; no Edit e no MultiEdit, ela entra por `or` na mesma expressão, e a exceção das linhas em branco não mudou.
- Mudanças geradas num pedido de mentira, 77.183 por ferramenta (Write, Edit e MultiEdit), com o hook da base e o do PR: nenhuma recusada antes passa a ser aceita; as 5.475 recusas novas são todas de mudança que tira decisão da conta do `forge-check`; nenhuma perda nas leituras conferidas foi aceita.
- Edição legítima: linha em branco, texto comum e arquivo CRLF seguem aceitos (`test_edicao_que_nao_muda_a_decisao_segue_livre`), e nas mudanças geradas nenhuma recusa nova ocorreu sem perda de decisão.
- Mesma leitura do `forge-check`: o hook tem função própria, com a expressão da linha presa por paridade em `tests/test_decisao_a_mao_recusada.py`. Nos 463.098 textos comparados, as duas funções deram a mesma conta; o A1 pede que isso fique em teste.
- Efeito coberto: `test_a_decisao_conta_em_cada_leitura` e `test_a_decisao_repetida_conta_cada_vez`. Os 4 testes do arquivo novo rodaram verdes aqui; a suíte e os 10 mutantes declarados são do CI.

Prova do CI, lida no `gh pr checks 2110`:

- ci: e9489b1bd35ed4190bf73f5ad470548a545fcdbb verde
