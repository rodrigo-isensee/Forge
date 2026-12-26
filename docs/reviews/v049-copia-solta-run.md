---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-run
commit: 676dc7ceaf4ffc8f91a21040f44ade49260b9919
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049, os registros de `.forge/run/` não seguram a cópia terminada (PR 1824, E1.4015)

## Achados
- A1 (bloqueante) bin/forge-copia:1201 · critério mudou: perda reproduzida e requisito do brief. Pasta com leitura negada ao lado dos registros não segura: o git só avisa no stderr, que `ler` descarta. A base recusa; aqui a cópia vai ao .lixo e, se a permissão volta, a rodada seguinte apaga o trabalho
- A2 (recomendado) bin/forge-copia:1579 · `.forge/run` com leitura negada derruba o `varrer` inteiro com PermissionError, porque o `listdir` está fora do `try`. Reproduzido igual na base; nada é apagado

## Parecer
Reprovado por um achado (A1). No resto, o diff faz o que o corte 1 e a decisão do dono de 26/12 12:53 pedem.

**Só os seis nomes.** `gerado()` compara a entrada inteira do status com um conjunto fechado de seis textos (bin/forge-copia:1167 e 1176): sem prefixo, expressão ou nome final. O conjunto é igual ao da decisão. A regra fica dentro da `sujeira()`, então `limpar` e `varrer` a usam nas duas conferências, antes e logo antes de apagar.

**O que segue segurando**, por teste do PR ou sonda minha:
- mudança, commit não enviado, stash e `.env`, com os seis registros ao lado;
- nome desconhecido, subpasta, outra pasta, quebra de linha no nome, pasta ou repositório com nome de registro;
- registro não ignorado; registro versionado e modificado, apagado ou só no índice (sonda); nome em caixa alta (sonda); `outro.txt` escondido pelo `.gitignore` de `.forge/run/` (sonda);
- link no lugar de `.forge` ou de `.forge/run`, com o alvo intacto.

**Link no lugar de um dos seis arquivos não segura.** O status o mostra como arquivo comum. Só o link some e o alvo fica; a segurança já aceitou isso no modelo de ameaças do corte (ataque A2 dele). Não rodei esse caso.

**Leitura negada não segura (A1).** A primeira versão deste parecer (commit dba9e4c77) aprovava, com o A1 como recomendado. Corrigi depois de ler o parecer de segurança, que bloqueia pelo mesmo ponto: o brief pede que a leitura negada segure, a decisão do dono só cobre a cópia em que só restam os registros, e a minha sonda também mostrou a perda. A primeira rodada do `varrer --apagar` move a cópia ao `.lixo` e falha; com a permissão de volta, a segunda apaga a nota. O buraco já existe na base para a cópia sem registros; com eles, a base segurava. Correção sugerida: na `sujeira()`, segurar quando o `git status` escrever no stderr, mesmo com rc 0, com teste no `limpar` e no `varrer --apagar` e um mutante. O teste precisa rodar sem o privilégio de root ou simular o aviso.

**Tamanho e escopo.** 15 linhas de código (12 adições e 3 remoções em `bin/forge-copia`), dentro do limite de 150, e um comportamento só. A linha mudada em `tests/test_testes_tocados.py` pertence a ele: o mapa esperado confere por igualdade os módulos que cobrem o `forge-copia`, e o módulo novo entra nessa lista.

**Testes.** Rodei só o que o diff toca: `tests.test_forge_copia_gerados` (7), a classe `Mapa` de `tests.test_testes_tocados` (27) e os casos de bytecode de `tests.test_forge_copia` (3), todos verdes. Os oito mutantes de `tests/mutantes/v049-copia-solta-run.json` morreram no job de mutação do CI. Nenhuma spec antiga do `forge-copia` perdeu a linha que cita.

**Sondas.** Rodadas com o programa da base e o da branch, em repositórios temporários e sem o poder de root de ignorar permissão.

**Afrouxamento.** O título traz `[afrouxa-regra: COPIA-LIMPAR-PYCACHE]` e a decisão do dono está no pedido. O rótulo espera as três revisões. Guardar e conferir a saída do `varrer --seco` novo é condição da instalação, não deste merge.

- ci: 676dc7ceaf4ffc8f91a21040f44ade49260b9919 verde
