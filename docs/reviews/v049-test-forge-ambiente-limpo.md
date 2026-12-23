---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-test-forge-ambiente-limpo
commit: 3cf49d6242c5bedb1aaacb1bd41e1dde00257170
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049-test-forge-ambiente-limpo (PR 1695, E1.3573)

## Achados
- A1 (bloqueante) tests/test_forge.py:9423 · `suite.run` aninhado refaz o `setUpModule`/`tearDownModule` do módulo e esvazia o `_estado` do `guarda_git`; o `tearDownModule` de fora compara nada, e a guarda do `.git/config` comum fica muda no processo que roda este teste. Reproduzido (S1, S2).
- A2 (recomendado) tests/test_forge.py:9376 · a leitura não acusa `env=os.environ.copy()`, `os.environ | {...}`, `dict(**os.environ)`, `env=com_gh_falso()` nem `env=sem_manutencao()`, que herdam tudo. Nenhuma está no arquivo hoje. Sugestão: acusar essas formas também no valor do `env=`.

## Sondas
- S1 · módulo test_forge com config vigiado temporário: teste novo, depois um teste que grava `[user]` nele · espera: tearDownModule acusa a mudança · obtido: 0 erros, a guarda não acusa
- S2 · a mesma sonda na ordem inversa: a sujeira antes do teste novo · espera: tearDownModule acusa a mudança · obtido: 0 erros, a guarda não acusa

## Parecer
Reprovado por A1. A correção das 32 chamadas está certa; o defeito está no teste que as prova.

**A1.** O `tests/guarda_git.py` guarda o `.git/config` do começo do módulo em `_estado` e o compara no fim. Os casos de `MUDADOS` são do mesmo módulo, então o `TestSuite.run` da linha 9423 chama o `setUpModule` de novo (sobrescreve o estado) e o `tearDownModule` (tira o estado). Quando o de fora roda, recebe `(None, None)` e passa calado. Controle: sem o teste novo, a mesma sujeira é acusada. O gatilho é qualquer teste do `test_forge` que mude o config comum no mesmo processo, antes ou depois; o verde do CI não mostra isso.

Conserto provado na sonda: dentro do `with` da linha 9422, trocar as duas funções do módulo por outras vazias, por exemplo `mock.patch.dict(globals(), setUpModule=lambda: None, tearDownModule=lambda: None)`. A sonda trocou as duas com `mock.patch.multiple` no módulo, com o mesmo efeito: a guarda voltou a acusar a sujeira posterior e os 21 casos seguiram verdes. O conserto pede um teste que falhe sem ele.

**Afrouxamento real: sim**, pelo A1: uma guarda da suíte deixa de valer no processo do teste novo. Fora dele, não: nenhum teste nem asserção saiu.

**Alguma chamada perdeu variável de que precisava?** Não. O diff muda só o `env=` das 32 (21 sem `env=`, 11 com cópia do `os.environ`) e mantém por cima o que cada uma definia (`HOME`, `PATH`, `TMPDIR`, `SAIDA`, `RC`). Saem `GIT_*`, `FORGE_*` e `CLAUDE_PROJECT_DIR`; nenhum desses testes conta com valor herdado delas, e o CI está verde. Passar das 16 é o que a etapa pede ("toda chamada").

**A leitura por `ast` deixa passar alguma forma?** Sim, as do A2. No arquivo de hoje não há buraco: listei o `env=` das 103 chamadas a `subprocess` e as montagens de `env`, e só ficam sem `env=` os dois `git ls-files` de leitura (linhas 2518 e 2594), fora da etapa.

**Vale o custo na suíte?** Sim. Aqui o teste levou de 15 a 25 s; ele é a única prova em execução de que a ferramenta não recebe o `GIT_DIR`, e a leitura não resolve `env=env`. Os 21 casos somam perto de 15 s, os mais caros com 2,9 s, 1,8 s e 1,7 s: se pesar, corte casos repetidos da mesma chamada, sem tirar o teste.

Tamanho: só teste e fragmento, sem código de produção. Mutação e suíte inteira ficaram no CI, como o brief manda. Lidos concluídos e verdes no `commit:`: os checks das 10 partes da suíte, as verificações longas, a instalação e a mutação; só `bateria (espera parecer)` estava pendente.

- ci: 3cf49d6242c5bedb1aaacb1bd41e1dde00257170 verde
