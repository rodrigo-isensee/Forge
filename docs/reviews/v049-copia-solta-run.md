---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-run
commit: 676dc7ceaf4ffc8f91a21040f44ade49260b9919
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049, os registros de `.forge/run/` não seguram a cópia terminada (PR 1824, E1.4015)

## Achados
- A1 (recomendado) bin/forge-copia:1201 · pasta com leitura negada não segura: o git só avisa no stderr, que `ler` descarta. Reproduzido: com os registros, a base recusa (rc 2) e a branch apaga em parte (rc 1); a pasta negada sobrevive. Sem registros, a base já faz igual
- A2 (recomendado) bin/forge-copia:1579 · `.forge/run` com leitura negada derruba o `varrer` inteiro com PermissionError, porque o `listdir` está fora do `try`. Reproduzido igual na base; nada é apagado

## Parecer
Aprovado. O diff faz o que o corte 1 e a decisão do dono de 26/12 12:53 pedem.

**Só os seis nomes.** `gerado()` compara a entrada inteira do status com um conjunto fechado de seis textos (bin/forge-copia:1167 e 1176): sem prefixo, expressão ou nome final. O conjunto é igual ao da decisão. A regra fica dentro da `sujeira()`, então `limpar` e `varrer` a usam nas duas conferências, antes e logo antes de apagar.

**O que segue segurando**, por teste do PR ou sonda minha:
- mudança, commit não enviado, stash e `.env`, com os seis registros ao lado;
- nome desconhecido, subpasta, outra pasta, quebra de linha no nome, pasta ou repositório com nome de registro;
- registro não ignorado; registro versionado e modificado, apagado ou só no índice (sonda); nome em caixa alta (sonda); `outro.txt` escondido pelo `.gitignore` de `.forge/run/` (sonda);
- link no lugar de `.forge` ou de `.forge/run`, com o alvo intacto.

**Link no lugar de um dos seis arquivos não segura.** O status o mostra como arquivo comum. Só o link some e o alvo fica; a segurança já aceitou isso no modelo de ameaças do corte (ataque A2 dele). Não rodei esse caso.

**Leitura negada não segura (A1).** Não bloqueia por três motivos: a causa está na `sujeira()` e é anterior a este PR; o corte 1 não pede essa guarda; e, nas sondas, a remoção falhou na pasta negada e a nota dentro dela ficou. O PR aumenta o alcance, porque antes os registros seguravam essas cópias por acaso. Risco que sobra: no `varrer --apagar` a cópia vai para o `.lixo`, e a varredura seguinte apaga a sobra se a permissão voltar. Sugestão para o cartão: na `sujeira()`, segurar quando o `git status` escrever no stderr, com teste de pasta em modo 000, antes de instalar a versão.

**Tamanho e escopo.** 15 linhas de código (12 adições e 3 remoções em `bin/forge-copia`), dentro do limite de 150, e um comportamento só. A linha mudada em `tests/test_testes_tocados.py` pertence a ele: o mapa esperado confere por igualdade os módulos que cobrem o `forge-copia`, e o módulo novo entra nessa lista.

**Testes.** Rodei só o que o diff toca: `tests.test_forge_copia_gerados` (7), a classe `Mapa` de `tests.test_testes_tocados` (27) e os casos de bytecode de `tests.test_forge_copia` (3), todos verdes. Os oito mutantes de `tests/mutantes/v049-copia-solta-run.json` morreram no job de mutação do CI. Nenhuma spec antiga do `forge-copia` perdeu a linha que cita.

**Sondas.** Rodadas com o programa da base e o da branch, em repositórios temporários e sem o poder de root de ignorar permissão.

**Afrouxamento.** O título traz `[afrouxa-regra: COPIA-LIMPAR-PYCACHE]` e a decisão do dono está no pedido. O rótulo espera as três revisões. Guardar e conferir a saída do `varrer --seco` novo é condição da instalação, não deste merge.

- ci: 676dc7ceaf4ffc8f91a21040f44ade49260b9919 verde
