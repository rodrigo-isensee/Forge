---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-suite-prazo-na-descoberta
commit: 4f1d51fcbc5e1f20e6babb41359cd7c1573df0e7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, prazo da parte na descoberta dos testes (E900.253, PR 1781)

**Afrouxamento real: não.** Comparado com a develop, o prazo só passou a contar mais cedo. O valor dele, a conferência de completude, os testes existentes e os códigos de saída seguem iguais.

## Parecer
Aprovado, sem achados. A mudança faz o que a etapa pede, num comportamento só, e reusa o encerramento e a anotação que já existiam.

- ci: 4f1d51fcbc5e1f20e6babb41359cd7c1573df0e7 verde

Rodada 51855935821, terminada com sucesso neste commit, com as 10 partes da suíte e a mutação da spec do PR. Fora dela ficou só `bateria`, que espera os pareceres.

### Perguntas do brief
- **O prazo vale na descoberta e na execução? Sim.** `por_parte` marca o começo antes da descoberta e passa o mesmo instante ao `Vigia`, então as duas fases dividem um total só. O trecho curto entre elas não tem alarme, mas conta no total.
- **Mata parte sã? Não encontrei caso.** O alarme é cancelado e esperado ao sair da descoberta, também quando ela levanta exceção, e não alcança a execução. O job mais longo da suíte neste CI levou 8 min 10 s, com o preparo, contra 12 min de prazo. No Diário, a maior medida anotada no teste é 911 s para o passo inteiro, que já inclui a descoberta, contra 1020 s. Fora do Actions não há prazo, como antes.
- **O nome do arquivo sai na anotação? Sim.** Sai o arquivo de `tests/` mais externo na pilha, isto é, o módulo que a descoberta importava, e não o auxiliar em que ele parou. O teste compara a linha `::error` inteira, com um `test_b.py` preso dentro de um `ajuda.py`. Nome fora do alfabeto seguro vira `arquivo não identificado`.
- **Os dois mutantes que caíram por erro valem? Sim.** São os de `scripts/suite-partes.py:180` (só arquivo de `tests/`) e `scripts/suite-partes.py:183` (pilha sem arquivo de `tests/`). A skill `qa-testing` aceita: erro do teste sob o mutante, com o controle verde, mata. Aqui o erro nasce na própria função sem a guarda, e não na montagem do teste: numa sonda em memória, sem a primeira ela levanta `ValueError` no `relative_to`; sem a segunda, `AttributeError` em `None.parts`. É o defeito que cada guarda evita, porque com a exceção a parte sairia vermelha sem a anotação.

### Conferências
- Testes: os quatro novos e o da parte sã, rodados aqui: 5 testes, OK, em 30,9 s.
- Desenho: a thread se justifica, porque o `discover` engole a exceção levantada no import. O encerramento fica num `finally`, então falha ao relatar ainda sai vermelha.
- Chamador sem prazo (`--modulos`): `comeco` fica `None` e não é usado, porque o `Vigia` só soma quando há prazo.
- Tamanho: 58 linhas novas no script, dentro do teto de 150. Fragmento do changelog presente.
- Limites que o PR declara, e aceito: `alarme.join()` sem mutante, por depender de corrida entre threads, e import preso em código C que não solta a trava do interpretador. Nesse segundo caso vale o corte do job, como na develop.
