---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-parada
commit: e7aebb99b93eb3ca3050f15ca04b9ee9f04cba0d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, a parada do `forge-copia` (PR 2030, volta 1)

Delta lido, por `forge-check parecer delta`: de `503e7170f62d2cee9c15870f2581bee48f479954` a `e7aebb99b93eb3ca3050f15ca04b9ee9f04cba0d`, 6 arquivos (`bin/forge-copia`, o fragmento, três specs de mutantes e `tests/test_copia_parada.py`). O parecer anterior, reprovado, está no commit `b9991ea0e`.

## Parecer
Aprovado. Os três achados anteriores fecharam, e o delta não trouxe achado novo.

afrouxamento real: não. Nenhuma recusa nem conferência sai: a criação desfeita apaga menos do que é de outro, e a parada alcança também o comando da versão. Risco: entre conferir a pasta de cima e removê-la resta um instante, que só alcança pasta vazia; o corpo do PR o declara.

**Achados anteriores**
- **A1, o CD46.** Fechou. O mutante é o mesmo; só o teste apontado mudou, para o que para a ferramenta com o `worktree add` já terminado e o registro ainda sem nota. A spec dele está verde no CI. O teste antigo continua na suíte.
- **A2, o comando da versão.** Fechou. Ele passa pelo `encerravel`, com teste próprio e o mutante PA21. Com terminal, só o comando para, não o que ele abriu; o corpo do PR declara esse limite.
- **A3, a `tabela()`.** Fechou. Ela compara também o espaço de PID, com teste próprio. O teste que falhava aqui na rodada anterior passou.

**Pastas de cima** (achado da segurança). Cada uma se guarda com o descritor aberto na criação e só sai se o caminho ainda leva a ela. O descritor aberto impede que o número da pasta se repita. Os casos da pasta refeita e do link no caminho têm teste, no clone e na worktree.

**Mutantes.** Nenhum ficou mais fraco:

| Mutante | O que mudou |
|---|---|
| CD50, PA16, PA19 | só o texto procurado, que acompanha a linha nova; a guarda retirada é a mesma |
| PA17 | outra forma de anotar a pasta que já existia; a guarda e o teste são os mesmos |
| CD46 | só o teste apontado |
| PA20, PA21 | novos, um por guarda nova |

As specs deles estão verdes no CI, o que exige todos mortos. O registro de cada mutante não foi lido.

**Testes.** Nenhum enfraqueceu. O do neto do hook ficou mais exigente: o shell da frente segue vivo, e o fim do terminal não encerra mais o neto no lugar da ferramenta. As afirmações dele não mudaram.

**A docstring do `ensaio`** é verdadeira, pela leitura: no sinal, a parada sobe, o `finally` apaga a pasta temporária e a ferramenta sai pelo mesmo sinal.

**Tamanho.** 100 adições e 50 remoções em `bin/forge-copia`: 150 linhas, no teto.

**Provas**
- `python3 -m unittest tests.test_copia_parada`: 22 testes, OK.
- `git merge-tree` com a `develop` em `6405e843401b0e7b7f8ed76587f17d6d5440ac37`: sem conflito.
- Não rodado aqui: a suíte inteira e a mutação; valem as do CI.

- ci: e7aebb99b93eb3ca3050f15ca04b9ee9f04cba0d verde
