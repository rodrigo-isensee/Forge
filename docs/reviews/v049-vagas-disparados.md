---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-vagas-disparados
commit: 068cad8f7c57669f11cf392fb822cc8c73e1e779
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v049 (E1.1567), PR 1407, ler_disparados em bin/forge_disparados.py (H1 das vagas cheias)

## Rodada 1 (E1.1567, head 4d4aacc2)
Escopo: o diff `e6738ce2..4d4aacc2` tem 3 commits (testes antes do código em `b1bfa79e`, o código em `d3fa4ddd`, o índice em `4d4aacc2`) e 5 arquivos: `bin/forge_disparados.py` (novo, 57 linhas), `tests/test_forge_disparados.py` (novo, 17 testes), a spec `tests/mutantes/v049-vagas-disparados.json` (8 mutantes), o fragmento `changelog.d/v049-vagas-disparados.md` e uma linha em `docs/indice-forge.md`. O tamanho fica dentro do teto (H1). O módulo ainda não tem chamador, como pede a seção 3 do desenho `v049-vagas-cheias-cortes`.

- ci: 4d4aacc27500925a10f072bf95f709bab58eaa93 verde
  - `gh pr checks 1407` (headRefOid 4d4aacc2): a suíte 1 a 10, as verificações longas, os passos, python 3.14, a instalação, o teto de pulados, a árvore provada, `bateria (suíte verde, falta parecer)` e `catraca (conferência)` estão em `pass`. Só `bateria (espera parecer)` segue pendente.
- Testes afetados, com ambiente limpo: `python3 -m unittest tests.test_forge_disparados` dá `Ran 17 tests`, `OK`.
- Mutantes: o `forge-mutante` recusou pela carga, então os 8 da spec foram aplicados à mão numa cópia do head, cada um com os testes que a spec declara e com `-B` (sem `.pyc`). Os 8 morreram: M1 a M3, M5 e M6 por falha de assertiva; M4, M7 e M8 por erro, no ramo que a guarda protege. Cada linha de guarda do diff tem um mutante: `:28`, `:29`, `:33`, `:39` (duas trocas), `:48`, `:52-53` e `:55`.
- Leitura:
  - O código segue o desenho: `em_voo`, `fechados`, `ler_disparados` e `TETO_DOS_DISPARADOS = 256`. Ele importa `hooks/agentes.py` com o `sys.path` mudado só durante o import e reusa `briefs_validos`, `ler_estado`/`EstadoIlegivel` e `arquivo_de_estado`, sem um segundo leitor do `agentes.json`.
  - A falha fica fechada: estado ilegível, raiz sem diretório comum ou união acima do teto devolvem None, nunca uma lista parcial (o critério de parada do desenho). O teto é aplicado à união já sem repetição, e T10 prova que 256 passa e 300 dá None.
  - A forma da saída vem dos regexes do hook (`BRIEF_GRAVAVEL`, `HASH_GRAVAVEL`), e T5 cobre os quatro forjados do ataque 2. Os `selados` vêm do chamador (H1b), que os lê do disco selado.
  - Os testes T1 a T13 são de comportamento. Eles usam um clone falso do Forge num temporário com `HOME` temporário (AR-4), e nenhum lê o texto da fonte.
- O item do Entregar (E1.1562, nos commits citados) bate com os commits.

Achado A1: a docstring de `bin/forge_disparados.py:3` diz "sem git, sem subprocesso", mas numa raiz de projeto `agentes.arquivo_de_estado` (`:47`) passa por `Hook.copia_principal`, que roda `git rev-parse --git-common-dir`. A sonda com `subprocess.run` trocado por um que falha levanta `AssertionError: subprocesso: ['git', ..., 'rev-parse', '--git-common-dir']`. Quando esse git falha, `copia_principal` devolve a própria worktree: o `agentes.json` lido passa a ser o da worktree, que não existe, e `ler_estado` o trata como começo legítimo. Reproduzi a sonda S1 do parecer da segurança numa worktree real de projeto. Sem mock, sai o brief em voo; com `_comum.git` devolvendo 128, sai `[]`. Isso é a leitura em dúvida virando lista parcial, que o critério de parada da seção 3 do desenho bloqueia, e fere o ataque 9 ("sem git, a função termina igual"). O T12 só cobre o clone do Forge.

critério mudou: na primeira leitura classifiquei o A1 como recomendado (só a docstring). Promovi-o a bloqueante quando a S1 provou o gatilho: com git falho, a raiz de projeto dá `[]` e não None, o que fere um requisito do desenho.

Sugestão (a mesma do parecer da segurança), uma das duas: (a) `ler_disparados` devolve None quando a raiz não é clone do Forge (`e_clone_do_forge`), até o H1b decidir sobre os projetos; ou (b) acha a cópia principal só pelo disco (`diretorio_comum`) e devolve None quando não há diretório comum. Nas duas, é preciso um T12 com raiz de projeto (worktree, com `subprocess.run` e `socket.socket` recusando) que espere None ou a lista da cópia principal, nunca `[]`, e um mutante declarado na guarda nova.

Na rodada 1, o A1 foi bloqueante (`bin/forge_disparados.py:47`) e a sonda S1 deu `[]` no 4d4aacc2. Os dois estão fechados na rodada 2.

## Rodada 2 (E1.1567, head 068cad8f), delta lido (4d4aacc2..068cad8f)
Li só o delta que o `forge-check parecer delta` aponta: `bin/forge_disparados.py`, `tests/test_forge_disparados.py`, `tests/mutantes/v049-vagas-disparados-2.json` e o fragmento do changelog. O resto ficou como lido na rodada 1.

- ci: 068cad8f7c57669f11cf392fb822cc8c73e1e779 verde
  - `gh pr checks 1407` (headRefOid 068cad8f): a suíte 1 a 10, as verificações longas, os passos, python 3.14, a instalação, o teto de pulados, a árvore provada, `bateria (suíte verde, falta parecer)` e `catraca (conferência)` estão em `pass`. Só `bateria (espera parecer)` segue pendente.
- Os testes vieram antes do código: o 9b35ab45 traz a classe `Projeto` (S1 e T12 de projeto), e o 068cad8f traz a guarda.
- A1 fechado: `bin/forge_disparados.py:49` devolve None quando a raiz não é clone do Forge (`e_clone_do_forge`, a opção (a) sugerida). A guarda vem antes do `arquivo_de_estado`, que rodaria git. `e_clone_do_forge` (`hooks/_comum.py:82`) só lê o disco (`.forge/versao` e o manifesto). As docstrings do módulo e da função e o fragmento do changelog dizem o novo caso de None.
- A S1 virou teste: com `_comum.git` devolvendo 128, a worktree de projeto dá None. O T12 de projeto recusa `subprocess.run`, `Popen` e `socket.socket` e dá None na worktree e na principal.
- Testes afetados: `python3 -m unittest test_forge_disparados` (em `tests/`) dá `Ran 19 tests`, `OK`. Os 17 da rodada 1 seguem verdes, então a guarda não fecha o caminho do clone do Forge.
- Mutante M9: a guarda nova é uma linha e tem um mutante (`if not agentes.e_clone_do_forge(...)` vira `if False`). O `forge-mutante` recusou pela carga (load1/nproc 1.00, teto 0.75), então apliquei o M9 à mão numa cópia do head (`git archive`). Os dois testes declarados, `Projeto.test_s1_...` e `Projeto.test_t12_...`, falharam (`FAILED (failures=2)`), e o M9 morreu.

## Parecer
Aprovado no head 068cad8f. O A1 da rodada 1 está fechado pela guarda de `:49`, com teste do ramo de falha (S1 e T12 de projeto) e o mutante M9, que morreu. O CI do head está verde fora dos checks que esperam o parecer.
