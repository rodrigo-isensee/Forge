---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-run
commit: 0c32f373dd56b14906a4a15f9e37f125ec188e93
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049, os registros de `.forge/run/` não seguram a cópia terminada (PR 1824, E1.4028)

## Achados
- A4 (bloqueante) bin/forge-copia:1209 · repositório aninhado em pasta ignorada, com commit e árvore vazia, e `.git` ou `.git/HEAD` sem leitura: o status sai com rc 0, sem lista e sem aviso. A cópia com os seis registros sai e o commit se perde; a base a segurava. Reproduzido
- A3 (recomendado) bin/forge-copia:1210 · aviso do git que não é de leitura também segura, e para sempre: um padrão negativo no `.gitattributes` versionado prende toda cópia do projeto (reproduzido). A tela mostra o aviso, mas não o arquivo nem o que fazer. Sugestão: dizer na mensagem como sair

## Sondas
- S1 · seis registros, `dados/` ignorada com repositório de um commit vazio, `dados/.git` em modo 000; `varrer --apagar` antes e depois de devolver a permissão · espera: fica e o commit sobrevive, como na base · obtido: vai ao .lixo, a 2ª rodada a apaga e o commit some
- S2 · o mesmo, com modo 000 só em `dados/.git/HEAD` · espera: fica e o commit sobrevive, como na base · obtido: apagada já na 1ª rodada

## Parecer
Reprovado por um achado novo (A4), na linha que o delta acrescentou. Os casos do A1 e do A2 da rodada anterior (parecer sobre 676dc7ceaf4ffc8f91a21040f44ade49260b9919, no commit 9f3aff04e) fecharam, mas o requisito por trás do A1, a leitura negada segura a cópia, ainda tem este furo. Quem revisou não escreveu o código.

**Correção deste parecer.** Publiquei antes, no PR, uma versão que aprovava este mesmo commit; ela não vale. Eu não tinha sondado o repositório aninhado. Mudei depois de ler os pareceres de segurança e QA, que bloqueiam por ele, e de reproduzir a perda com sonda minha, na branch e na base.

**A4, correção sugerida.** Não depender só do aviso do git: segurar a cópia que tem `.git` abaixo da raiz, ou pasta que a própria limpeza não consegue percorrer. Com teste das duas sondas no `limpar` e no `varrer --apagar`, e um mutante da guarda nova. A ideia é da segurança; não a testei.

**Delta lido:** de 676dc7ceaf4ffc8f91a21040f44ade49260b9919 a 0c32f373dd56b14906a4a15f9e37f125ec188e93, em `bin/forge-copia`, nos testes, na spec de mutantes e no fragmento.

**A1, casos relatados: fechados.** A `sujeira()` agora segura a cópia quando o `git status` escreve na saída de erro, mesmo com rc 0. Como ela serve ao `limpar` e ao `varrer`, antes e logo antes de apagar, a regra vale nos dois. Repeti a perda da rodada anterior com o programa da branch: na primeira rodada do `varrer --apagar`, com `.forge/run/sub` sem leitura, a cópia fica e a tela cita a pasta; com a permissão de volta, a segunda rodada também a segura, agora por arquivo ignorado. Também seguram: `.forge` inteira sem leitura, `.forge/run/sub` em modo 0444 e pasta vazia sem leitura.

**A2 fechado.** O `listdir` entrou no `try`. Com duas cópias e `.forge/run` de uma delas sem leitura, o `varrer --seco` termina com rc 0, segura só essa e solta a outra.

**Aviso comum do git que prende cópia boa.** Existe, mas nas cópias reais lidas não apareceu, e o erro vai para o lado seguro: a cópia fica.

| Situação sondada | Resultado |
|---|---|
| padrão negativo no `.gitattributes` versionado | fica, enquanto a linha existir (A3) |
| branch local chamada `HEAD` | fica |
| `~/.config/git/ignore` sem leitura | fica |
| `GIT_TRACE=1` no ambiente | fica, enquanto a variável existir |
| `autocrlf` com `safecrlf`, `fsyncObjectFiles`, `commentChar=auto`, `safe.directory` relativo, `index.version` inválida, `excludesFile` ausente, `gc.auto=1` | sai |
| `origin/HEAD` que aponta para ref apagada | sai |

Das 58 cópias em `~/.forge-contrib/wt`, li as 25 primeiras: nenhuma tem aviso do `git status`.

**O motivo na tela.** Basta para a pasta sem leitura: diz a pasta e "Permission denied". Nos outros avisos, mostra o texto do git, sem dizer como sair (A3). No caso do A2, "uso recente (menos de 60 min) ou que não consegui ler" junta duas causas, e quem lê não sabe qual foi; aceitável, porque a cópia fica nos dois casos.

**Testes.** `tests.test_forge_copia_gerados`: 11 testes, todos verdes na minha cópia. Os 10 mutantes das duas specs (`tests/mutantes/v049-copia-solta-run.json` e `tests/mutantes/v049-copia-solta-run-2.json`) morreram no job de mutação do CI, inclusive os dois das guardas novas (bin/forge-copia:1209 e 1590). Nenhum deles cobre o A4.

**Tamanho.** 29 adições e 12 remoções em `bin/forge-copia` no PR inteiro, dentro do limite de 150.

**Não verificado.** `.gitignore` ou `.gitattributes` versionado como link: não sondei, porque o hook `conformidade` recusou o comando. Pela regra nova, se o git avisar, a cópia fica.

**Afrouxamento.** O rótulo `afrouxa-regra` espera as três revisões. Guardar e conferir a saída do `varrer --seco` novo segue como condição da instalação, não deste merge.

- ci: 0c32f373dd56b14906a4a15f9e37f125ec188e93 verde
