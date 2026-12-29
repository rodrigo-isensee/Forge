---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-log-check-sem-tmpdir
commit: 2796d06dec57fa2919f2d37ec79d4457f73c3591
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, registro de checks sem TMPDIR (E900.687, PR 1942)

**Veredito:** aprovado, sem achado. O diff só toca `tests/test_fechar_log_check.py` e o fragmento do changelog; o `bin/forge-fechar` não muda.

Gatilhos: nenhum da lista da R-SEGURANCA.

afrouxamento real: não. Nenhum teste nem asserção saiu, nenhum valor esperado mudou e nenhum controle do Forge foi tocado.

- ci: 2796d06dec57fa2919f2d37ec79d4457f73c3591 verde

## Achados

## Sondas

## Respostas do brief
- **O programa falso só vale dentro do teste?** Sim. Ele é gravado em `bin/` da pasta temporária do próprio teste (`tests/test_fechar_log_check.py:34`) e só é achado pelo `PATH` do ambiente que o teste passa ao processo filho (`tests/test_fechar.py`, `AmbienteFechar.setUp`). O ambiente de quem roda a suíte não muda, e a pasta é apagada no fim.
- **Algum arquivo do repositório ou da máquina é tocado?** Não pelo diff: o falso só chama o programa real, com a pasta temporária do teste como destino. Depois das duas execuções, a árvore da cópia seguiu limpa. Os dois caminhos escritos no falso são escapados para o shell.
- **Alguma recusa do fechamento deixou de ser conferida?** Não. As recusas que este arquivo confere (check vermelho, modo da pasta do log, link simbólico, caminho que não é pasta) seguem com as mesmas asserções. O falso repassa os argumentos e o código de saída do programa real, então a criação do log, que recebe o caminho completo, continua na pasta que o teste indica.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a mutação e a catraca terminaram verdes; só o check que espera os pareceres está pendente. Aqui rodou só `tests/test_fechar_log_check.py`: 12 testes verdes com `TMPDIR` e 12 verdes sem a variável.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e execução local do arquivo de teste. As três falhas de antes da mudança, descritas no PR, não foram reproduzidas aqui.
