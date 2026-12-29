---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-controle-nomeia
commit: 1744fb0e664ac7eefcc36c6a0fc774d7a2602063
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049 (E1.4320, PR 1911)

## Parecer
Aprovado. A linha do controle vermelho passa a dizer quais testes caíram. O veredito e o código de saída não mudam.

- ci: 1744fb0e664ac7eefcc36c6a0fc774d7a2602063 verde

No CI desse commit, o job de mutação da spec do diff passou. Aqui rodei só `tests/test_mutante_controle_nomeia.py` (`Ran 10 tests`, `OK`). A suíte e a mutação são as do CI.

### Tamanho: cabe num PR só
O diff soma 239 adições e 5 remoções, mas o código são 23 linhas, todas em `bin/forge-mutante` (19 e 4). O resto é teste, spec de mutantes e fragmento, que não contam no teto de 150. É um comportamento só, e cortar separaria o código da prova dele.

### O PR 1897, que entrou depois da base
O conjunto segue certo. O CI deste PR rodou antes daquele merge, então conferi a união à parte, com a `develop` em 9464fd2f4bad9b957eb3ab1fe9976024ccbbd4c2:

- a união sai sem conflito, e nenhum arquivo deste PR mudou na `develop` desde a base;
- a regra nova da catraca, a do mutante retirado, rodada sobre a união, não acusa nada: este PR só acrescenta uma spec, não edita nem apaga outra;
- os 559 trechos `de` das specs que apontam para `bin/forge-mutante` foram contados na base e no head: só os oito novos mudam de contagem, de zero para um. Nenhuma spec antiga perdeu o alvo.

Não rodei a suíte sobre a união.

### A lista exata de `tests/test_testes_tocados.py`
Segue por igualdade: o `assertEqual` compara o plano inteiro, e a mudança é um nome a mais, o do módulo novo, que declara cobrir `bin/forge-mutante`. Na mesma linha sumiu o espaço depois de uma vírgula; é só formato, não pede volta.

### Quem lê a linha
O `scripts/placar-mutacao.py` e o `scripts/anotar-motivo.py` reconhecem a linha pelo começo (`<id> · controle vermelho · `), que não mudou. A lista entra no fim, depois do aviso de teste fora do commit. O id passa pelo `sem_controle` antes de sair, então não quebra a linha nem forja outra.

### Afrouxamento
afrouxamento real: não. O controle segue vermelho nos mesmos casos e com saída 2: a condição que decide entre `ok` e `vermelho` é a mesma, e a função `veredito` não foi tocada. O estado guardado ganhou a lista depois de uma quebra de linha, e o código a separa antes de comparar. Nenhuma asserção saiu nem ficou mais frouxa.

### Boas práticas
Das regras decididas por leitura, nomes, tamanho das funções e regras com ID estão em ordem. O texto de ajuda do script e o fragmento em `changelog.d/` acompanham a mudança. A segurança fica com o parecer próprio.
