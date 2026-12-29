---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-vermelho-k
commit: ebd3c79174c55be29758eba80c1c7d72afef1fbb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, prova do vermelho com filtro (PR 1969, E900.844)

afrouxamento real: não. O `-k` com `--modulos` era recusado e passa a ser aceito, mas a rodada se declara restrita na saída e no registro, e nenhum portão lê esse veredito. Rodar menos que o módulo já era possível com `M.Classe.teste`. As outras recusas seguem, e entra uma nova: filtro que não casa com teste nenhum.

## Achados
- A1 (recomendado) bin/forge-testes:1452 · Com `-k` repetido, o filtro que não casa com nada não é apontado: `-k test_dois -k inexistente` sai 0 e as linhas de restrição citam os dois. Quem lê só o código de saída e a última linha pode supor que os dois rodaram. Sugestão: listar o filtro sem par.

## Parecer
Aprovado, com um recomendado, que não devolve a entrega.

**Sem `-k`.** Pela leitura do diff, a saída, o registro, os códigos e o carregador são os de antes; os testes novos fixam a saída e o registro da rodada por classe e a classe sem teste. Só muda o texto da recusa do `-k` sem `--modulos`, que continua recusado.

**Com `-k`.** A mesma lista de filtros vai ao executor das duas cópias, em JSON e num argumento só. O filtro que não casa em uma das cópias, ou nas duas, sai 2, sem veredito, e a linha diz em qual. O carregador do filtro é próprio e não alcança o que um teste use.

**A prova diz que é restrita.** A primeira e a última linha dizem o filtro, e o `testes.log` grava `modo=vermelho-restrito` com `filtro=`. Isso vale também para o filtro vazio, que casa com tudo.

**Filtro repetido: engana?** Pouco. O veredito sai por teste, com o nome, e o filtro sem par não ganha linha de prova; a última linha nega que a rodada valha como a inteira. O engano possível é o do A1, de quem não lê as linhas dos testes. O PR já declara esse limite.

**Quem lê a saída.** Busquei `--vermelho`, `modo=vermelho`, `H=ok` e `testes.log` em `bin/`, `hooks/`, `scripts/`, `.githooks/`, `.github/`, `skills/`, `agents/`, `templates/`, `docs/regras/`, `docs/engineering/` e `tests/catraca.py`: nenhum código interpreta o veredito, e nenhuma skill ou modelo de parecer aceita a prova restrita como inteira. O hook de carga continua tratando `--vermelho` como pesado, com ou sem `-k`.

**Sondas.** Três, no repositório de brinquedo dos testes: filtro repetido com um sem par (saída 0, o A1), filtro vazio (roda tudo e se declara restrita) e filtro com a caixa trocada (saída 2).

**Testes e guardas.** Cada guarda nova tem teste de comportamento e mutante declarado, em `tests/mutantes/v052-testes-vermelho-k.json` e `tests/mutantes/v052-testes-vermelho-k-2.json`.

**Provas.** `python3 -m unittest tests.test_forge_testes_vermelho_k tests.test_forge_testes_vermelho_teste`: 16 testes, OK. A suíte e a mutação são as do CI, verdes no head.

- ci: ebd3c79174c55be29758eba80c1c7d72afef1fbb verde
