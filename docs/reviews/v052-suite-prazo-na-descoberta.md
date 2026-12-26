---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-suite-prazo-na-descoberta
commit: caf09d954e2be2b8d09bc3cc3c31d75700a2475f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, prazo da parte na descoberta dos testes (E900.342, PR 1781)

**Afrouxamento real: não.** O delta só acrescenta um teste e um mutante. Nenhum teste, prazo ou código de saída existente mudou, e `scripts/suite-partes.py` é o mesmo já aprovado.

## Parecer
Aprovado, sem achados.

- ci: caf09d954e2be2b8d09bc3cc3c31d75700a2475f verde

Rodada 51860946024, terminada com sucesso neste commit, com as 10 partes da suíte e a mutação da spec do PR. Falta só o check que espera o parecer.

Delta lido: `4f1d51fcbc5e1f20e6babb41359cd7c1573df0e7..caf09d954e2be2b8d09bc3cc3c31d75700a2475f`. Fora dos pareceres, são 12 linhas em `tests/test_suite_partes.py` e o mutante novo em `tests/mutantes/v052-suite-prazo-na-descoberta.json`. O parecer anterior (commit `cae367bd6`) segue valendo para o resto, com a correção abaixo.

### Correção do parecer anterior
Aceitei `scripts/suite-partes.py:216` (`alarme.join()`) sem mutante, por depender de corrida entre threads. O QA mostrou que o caso se reproduz atrasando o encerramento do alarme. O delta cobre essa linha.

### Perguntas do brief
- **O teste prova a espera pelo alarme? Sim.** Ele deixa o import terminar quando o subprocesso morre e atrasa em 3 s só o encerramento feito pela thread do alarme. Sem a espera, a thread principal segue para a execução e relata antes, com outra causa. O teste compara a lista inteira de linhas `::error`, então reprova tanto a causa errada quanto uma segunda anotação.
- **O mutante segue a prática? Sim.** Troca a linha 216 por `pass`, aponta só o teste novo, e o trecho está no lugar (`forge-mutante --conferir`). No CI, mutante sobrevivente reprova o check, e ele está verde neste commit.
- **Enfraquece teste existente? Não.** O commit não tira nem altera linha de teste. A única linha trocada na spec ganhou a vírgula do JSON.

### Conferências
- Rodados aqui: o teste novo e o do módulo preso no import, 2 testes, OK, em 17,7 s, com a máquina carregada.
- O mutante novo não rodou aqui: a ferramenta recusou duas vezes por falta de CPU na máquina. A prova da morte dele é o check do CI.
- Margem de tempo: os 3 s de atraso só decidem o resultado sob o mutante. Com a linha no lugar, a thread principal espera o alarme, demore ele quanto demorar.
