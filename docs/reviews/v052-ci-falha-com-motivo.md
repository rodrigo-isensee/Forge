---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-ci-falha-com-motivo
commit: 64f4efe2337257411d31980cda96e7f256219500
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052, motivo da falha do CI em anotação (E900.78, PR 1734, 2.ª rodada)

**Afrouxamento real: não.** Os três passos devolvem o código do comando original, e nenhum check, teste, permissão ou condição de bloqueio saiu ou ficou mais brando.

## Achados
- A10 (recomendado) scripts/anotar-motivo.py:68 · o fim do registro substitui os avisos já montados em vez de promovê-los a erro: catraca vermelha só com 12 arquivos protegidos anota 8, e 4 somem sem contagem. Reproduzido. Trocar o nível dos que existem e usar o fim do registro só sem nenhum.
- A11 (recomendado) scripts/anotar-motivo.py:19 · o aviso da catraca `...; vale como sem rótulo.` cai como ruído pelo prefixo `catraca: `: com a API sem resposta nos eventos do PR, a anotação traz a regra e não a causa. Reproduzido. Deixar essa forma fora do ruído.
- A12 (recomendado) scripts/anotar-motivo.py:19 · as linhas `rotulados: ` do PR de promoção só informam e não estão no ruído: com 8 ou mais no fim, elas ocupam a anotação e a regra some. Reproduzido com registro montado. Incluir o prefixo e um caso no teste.

## Parecer
Aprovado. Os quatro bloqueantes da primeira rodada fecharam. Os três achados novos são de casos raros em que a anotação sai como erro, mas incompleta; o resultado do check não muda, e o registro segue inteiro.

- ci: 64f4efe2337257411d31980cda96e7f256219500 verde

Fora dele ficaram `bateria (pareceres)` e `bateria`, pelos pareceres reprovados da primeira rodada.

### Achados da primeira rodada
- **A1, fechado.** O cabeçalho e os avisos do executor viraram ruído; a queda anota o traceback.
- **A2, fechado.** O `outcome` do passo chega ao anotador; vermelho sem linha de regra anota o fim do registro.
- **A3, fechado.** A falta na lista da main e a linha `vermelho, não espera` saem como erro, e passo vermelho nunca sai só como aviso.
- **A4, fechado.** A guarda do anotador ausente tem teste do ramo de falha e mutante.
- **A5, fechado.** Um teste roda os dois passos em sequência e prende o nome do registro e o `2>&1` nos três casos.
- **A6, fechado.** A décima anotação termina com a contagem do que não coube.
- **A7, fechado.** As mensagens da catraca saem das funções dela. O cabeçalho e as classes do executor seguem à mão, na forma que ele imprime.
- **A8, fora** por decisão técnica do pedido (E900.73).
- **A9, fechado.** Há um caso por classe que reprova, e o mutante repetido saiu.

### Sondas da primeira rodada, refeitas
- S1, cabeçalho e traceback na mutação: uma anotação de erro com o `KeyError`, sem o cabeçalho.
- S2, só traceback na catraca: uma anotação de erro com o `KeyError`.
- S3, espera seguida da falta na lista da main: erro na lista, aviso no arquivo protegido.
- S4, API sem resposta e arquivo protegido: erro na linha `vermelho, não espera`, aviso no protegido.
- S5, `&&` no lugar de `||` na guarda do anotador ausente, em cópia de brinquedo: dois testes ficam vermelhos.

Também passei ao anotador a saída real do executor com spec ausente e a da catraca com base ilegível: as duas viram um erro com o motivo.

### Perguntas do brief
- **O script próprio é o corte certo? Sim.** `falhas-no-resumo.py` lê o formato do `unittest`; o da mutação e o da catraca são outros. O script reusa dele a limpeza e o escape e, da catraca, o reconhecimento do arquivo protegido, sem cópia.
- **O teste da decisão do dono segue inteiro? Sim.** `tests/test_testes_tocados.py` não muda, `NaoEPortao` passa e `.github/` não cita o `forge-testes`. O mutante que o traria de volta está declarado.

### Mutantes
- Conferi por leitura cada mutante das specs `-3`, `-4` e `-5` contra o teste que declara: todos caem na asserção da própria guarda, menos o da carga da catraca ausente (`scripts/anotar-motivo.py:41`), que cai porque o anotador quebra, e esse é o defeito que a guarda evita.
- As cinco specs estão verdes na mutação do CI deste commit. `forge-mutante --cobertura` não acha condição sem mutante, e `--conferir` acha todos os trechos no lugar.
- **As specs `-4` e `-5` cabem na entrega.** São as guardas desta volta, e a regra manda abrir outra spec ao passar de oito mutantes. Não contam no tamanho nem trazem comportamento novo.

### Conferências
- Testes do diff e `NaoEPortao`: 31 testes, OK.
- Tamanho: 124 linhas de código, dentro do teto de 150.
- Delta lido: de 1cd5be28e a 64f4efe23. Depois dele, a branch só tem os pareceres de segurança e de devops.
- O passo de anotação da catraca só roda de verdade depois que o anotador estiver na base; até lá, a prova é o teste.
