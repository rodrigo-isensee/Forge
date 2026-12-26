---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-manifesto-ilegivel
commit: a35a556272ccda51f74eff77e47ea2c5dcc6afc7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, E900.297 (PR 1792)

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:173 · projeto com `.forge/versao` e manifesto quebrado sai com erro, embora o marcador já responda que não é o Forge (com manifesto íntegro o piso é vazio). A mensagem "não dá para saber" não vale ali, e nenhum teste fixa o caso. Decidir pelo marcador antes, ou fixar em teste.
- A2 (recomendado) skills/esperar-estado/envio-longo.md:59 · a lista de causas do `fim=erro` não cita o manifesto do plugin ilegível nem o git sem resposta. Quem recebe a saída não acha ali o que corrigir. Acrescentar as duas causas.
- A3 (recomendado) bin/forge-vigiar-ci:171 · a leitura que separa ausente de ilegível já existe no `ler_json` do `bin/forge-doutor`, que também recusa o que não é arquivo regular. Na próxima mudança desse trecho, levar esse leitor a um módulo comum em vez de manter dois.

## Parecer
**Aprovado.** A mudança faz o que a etapa pede: com o manifesto do plugin presente e ilegível, o vigia sai com `fim=erro` e código 2 em vez de vigiar sem o piso. O diff é pequeno, com um comportamento só, e a docstring, a mensagem e o fragmento do changelog dizem o mesmo que o código. Os três achados não seguram o merge.

- ci: a35a556272ccda51f74eff77e47ea2c5dcc6afc7 verde

### A leitura do manifesto repete algo que já existe?
Em parte, e a repetição se justifica neste item.
- `tem_manifesto_do_forge` (`hooks/_comum.py:72`) e `e_o_forge` (`bin/forge-check:13789`) leem o mesmo arquivo, mas devolvem falso tanto para o ausente quanto para o ilegível. É essa perda de distinção que causava o defeito, então nenhum dos dois serve sem mudar o contrato de todos os que os chamam.
- A decisão de ser ou não o Forge continua só no `e_o_forge`: a leitura nova não confere o nome e não cria uma segunda definição. O custo é ler um arquivo pequeno duas vezes, uma vez por execução.
- O leitor que já separa os dois casos é o `ler_json` do `bin/forge-doutor`, um executável, não um módulo comum. Reaproveitá-lo pede uma extração fora deste escopo (A3).

### Sair com erro também em projeto comum com manifesto quebrado é certo?
É aceitável, mas mais rígido do que o necessário.
- Sem `.forge/versao`, o erro é o certo: sem ler o nome não há como saber de quem é a cópia.
- Com `.forge/versao`, a resposta já existe sem o manifesto: o `e_o_forge` responde que não é o Forge antes de lê-lo. O erro ali é uma parada a mais, não uma dúvida real (A1).
- Não bloqueia: o efeito é uma parada explícita, nunca um verde indevido; só alcança projeto que também é plugin e está com o manifesto inválido, que precisa de conserto de qualquer forma; e o PR declara a mudança.

### Há afrouxamento real?
**afrouxamento real: não.** Comparado com a develop, só o manifesto ilegível muda de resultado, e muda para erro. O piso, os exigidos e o veredito são os mesmos. Nenhuma asserção saiu: a do git sem resposta segue exigindo a saída exata, com o texto novo. O mutante alterado em `tests/mutantes/v052-vigia-piso-do-forge.json` acompanha a linha trocada e guarda a mesma regra.

### Provas
- CI do commit revisado, terminado: suíte nas 10 partes, `bateria (python 3.14)`, verificações longas, instalação e `catraca` verdes. O agregador ficou no nome de espera, só pela falta de parecer.
- Mutantes: o PR os dava como não executados; a mutação das duas specs do diff rodou no CI desse commit e está verde.
- `python3 -m unittest tests.test_vigiar_ci` na cópia de revisão: 62 testes, `OK`.
- `piso_da_copia` em 16 repositórios de brinquedo (manifesto do Forge, de outro plugin, quebrado e ausente; com e sem `.forge/versao`; na raiz e em subpasta): piso só no manifesto do Forge sem o marcador, erro nos 4 de manifesto quebrado, vazio nos demais.

### Regras de leitura
Nomes, tamanho das funções e duplicação: conferidos, com o A3. Regras com ID e ADRs: sem desvio; o vigia segue só de leitura, sem custo (`R-CUSTO`). Segurança: parecer próprio (`R-SEGURANCA`). Arquivo de produção com teste: `catraca` verde no CI.
