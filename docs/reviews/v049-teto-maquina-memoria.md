---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teto-maquina-memoria
commit: 769a2cb9c6a4db70304d1055c46842c8fbb50a74
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1170), PR 1363, total da máquina pela soma do teto_agentes

## Rodada 1 (E1.1170, head b86f2b33)
Escopo: diff `572c8ee3..b86f2b33`, 3 commits (`d24ee69e`, `35fd3794`, `b86f2b33`) em 5 arquivos: `hooks/agentes.py` (+28/-10), `bin/forge-testes` (+1/-1), `tests/test_teto_maquina_memoria.py` (novo), `tests/mutantes/v049-teto-maquina-memoria.json` (novo) e o fragmento `changelog.d/v049-teto-maquina-memoria.md`. Classe C (código de controle: o hook `agentes`).

- ci: b86f2b33ae8d819044fbc49ded706ccbd3e1af31 verde
  - Run 48315455136 (CI, headSha b86f2b33, `completed success`) e run 48315454902 (Catraca, headSha b86f2b33): suíte 1/10 a 10/10, instalação, verificações longas, passos, teto de pulados, `catraca (conferência)` e `árvore já provada na develop` em `pass`. Pendente só `bateria (espera parecer)`, que espera os pareceres.
- Testes afetados no head: `python3 -m unittest test_teto_maquina_memoria` (em `tests/`) dá `Ran 9 tests`, `OK`. Com o `hooks/agentes.py` da base 572c8ee3, os mesmos testes dão `FAILED (failures=2, errors=15)`: o ataque 1 falha (`test_1_dois_projetos_..._recebe_6`, mem 12 e 16 GB). Os ataques 2 a 5 passam na base e no head, ou seja, o comportamento é igual ao de hoje.
- Mutantes: o `bin/forge-mutante` recusou rodar porque a carga estava acima do teto (load1/nproc 1.00, teto 0.75). Rodei os 7 à mão, numa cópia do head em `$TMPDIR`, cada um com os testes da spec, e todos morreram (M1 a M7). O M5 morre por `TypeError` (`sum` com None), que também conta como morte. `--cobertura --base 572c8ee3`: as linhas 304, 307, 386, 387 e 1567 estão cobertas pelos mutantes M1, M3, M4, M5 e M6. `--conferir --base 572c8ee3`: "o trecho de cada spec do diff está no lugar".
- Guardas do diff: há seis linhas de condição, cada uma com o seu mutante. São elas o `if config.get("teto_agentes")`, o `except` largo, o `type(teto) is int and teto > 0`, o `if teto_de else [None]`, o `if None not in tetos` e o `None if memoria is None`. O M7 é a mais. Cada guarda tem teste do ramo de falha por comportamento, sem ler a fonte.
- Sensível da catraca (o pedido do brief). A trava de memória e a carga alta continuam recusando igual:
  - `carga_alta` e o bloqueio `memória baixa` do `lancar` não mudaram e rodam antes do `recusar_pela_maquina` (`hooks/agentes.py:1603`, antes de `:1628`);
  - o teto do projeto (`len(agentes) >= teto`) segue antes da máquina;
  - sem a medida de memória, o `teto_de` é None e o total fica o `teto_adaptativo` de antes;
  - os ataques 2, 3 e 5 provam isso em subprocesso, com o hook inteiro;
  - o `bin/forge-testes` só soma o módulo novo à tupla `FORGE_CHECK`.
- Leitura (checklist da skill):
  - O código faz o que o cartão pede. A soma foi escolhida no lugar do maior, com justificativa no PR: só a soma dá 6 para cada um com a divisão por peso.
  - A soma só vale se todos os projetos ativos têm `teto_agentes`, o que é conservador.
  - O `teto_configurado` reaproveita o `calcular_teto`, a fonte única que o hook e o forge-check usam, com `teto_maximo` e `ritmo`, sem duplicar a regra.
  - Config de outro projeto que seja ilegível ou fora da forma vale None e nunca derruba o disparo. Projeto com o `teto_maximo` como texto também vale None, porque o `TypeError` é capturado.
  - O teto deste projeto vem da `pasta_da_config` (a mesma pasta do peso, A1 da segurança). O dos outros projetos vem da pasta da cópia principal no registro da máquina. É coerente com o teto que cada hook calcula para si.
- O cartão fala em "piso e folga". O hook não tem folga, só o piso (`piso_memoria_gb`). O autor leu "a trava de memória que continua recusando" como a trava atual, e essa leitura bate com a decisão do dono 1a ("com prova de que a trava de memória continua barrando"). Não é achado.
- Tamanho (H1): 15 linhas de código em `hooks/agentes.py`, o resto é docstring. Um comportamento só.
- Commits: Conventional Commits em português, um por mudança coerente. Os itens do Entregar do autor (E1.1160 código, E1.1169 mapa do forge-check) têm commit.
- `achados-recorrentes.md` (PA-7):
  - AR-1: a lista de mutantes está completa;
  - AR-2: o ramo de falha tem teste;
  - AR-4: o teste reaproveita o `Base` de `tests/test_maquina_teto.py`, que fixa o ambiente, sem mudança no diff;
  - AR-12: o `--conferir` passou.
  - Nenhuma classe se repete aqui.
- Segurança: o hook passa a ler o `.forge/config.json` dos outros projetos ativos, um por projeto, sob a trava da máquina. O parecer é do `security-engineer`, em paralelo; não o refaço.

## Rodada 2 (E1.1185, head 769a2cb9, só o delta)
Escopo: `forge-check parecer delta` deste parecer, intervalo `b86f2b33..769a2cb9`, commits `d4daadd4`, `5e29e936` e `769a2cb9` (voltas 1 e 2, A1 e A2 da segurança). Delta lido: `hooks/agentes.py:298-310` (`teto_configurado`), `tests/test_teto_maquina_memoria.py` (+2 imports, classes `LeituraDoOutroProjeto` e `UmaAberturaSo`), `tests/mutantes/v049-teto-maquina-memoria.json` (âncora do M2) e `tests/mutantes/v049-teto-maquina-memoria-2.json` (novo, M8 a M10). O resto foi lido na rodada 1 e não mudou.

- ci: 769a2cb9c6a4db70304d1055c46842c8fbb50a74 verde
  - Run 48335914990 (CI) e 48335914966 (Catraca), os dois com headSha 769a2cb9: suíte 1/10 a 10/10, instalação, verificações longas, passos, python 3.14, teto de pulados, `catraca (conferência)` e `árvore já provada na develop` em `pass`. Pendente só `bateria (espera parecer)`.
- Testes do item no head: `python3 -m unittest test_teto_maquina_memoria` (em `tests/`) dá `Ran 15 tests`, `OK` (eram 9; mais 4 do A1 e 2 do A2).
- Mutantes: o `bin/forge-mutante` recusou de novo pela carga (load1/nproc 1.00, teto 0.75; nada executado). Não rodei à mão. Li o log do autor, `forge-mutantes-melhoria-v049-teto-maquina-memoria.log`, com `head=769a2cb9…` gravado pela ferramenta e os hashes das duas specs iguais aos da árvore (`3a517587…` e `95ab0848…`): M1 a M10 morreram, `rc=0`. `--cobertura --base b86f2b33` dá a spec editada e a linha 306 coberta pelo M10.
- Guardas do delta, um mutante por linha: o `except` com `RecursionError` (M8, e o M2 reancorado no mesmo `except`), a leitura por `_maquina.ler_regular` (M9) e o ritmo do dict já lido (M10). Os testes são de comportamento: FIFO com alarme de 3 s, link simbólico, arquivo acima de `TETO_DE_BYTES`, JSON fundo abaixo do teto e a troca do arquivo depois da leitura (por FIFO e por link), sem ler a fonte.
- Leitura:
  - A1: o config de outro projeto passa pelo mesmo `ler_regular` (`O_NOFOLLOW | O_NONBLOCK`, `S_ISREG`, teto de bytes) que a trava da máquina já usa para os seus arquivos. Não há leitor novo.
  - A2: o `ritmo` sai do dict lido e passa por `ritmo_valido`, com `RITMO_PADRAO` como padrão. É o mesmo resultado que `ritmo_do_projeto` dava, e o arquivo só se abre uma vez. Config que não é objeto continua dando None pelo `AttributeError`, como antes.
  - Toda falha do delta dá None, ou seja, o total de antes. Nada recusa o disparo por causa do config de outro projeto.
- Sensível da catraca: o delta não toca em `carga_alta`, no bloqueio `memória baixa`, no teto do projeto nem no `bin/forge-testes`. A trava de memória e a carga alta continuam recusando igual à rodada 1.
- Tamanho (H1): mais 4 linhas de código em `hooks/agentes.py`, o resto é docstring e teste. Commits em Conventional Commits, um por correção.
- `achados-recorrentes.md` (PA-7): AR-1 (lista completa, M8 a M10), AR-2 (ramo de falha com teste) e AR-12 (`--conferir` no lugar, pelo log do autor). Nenhuma classe se repete.
- Segurança: o A1 e o A2 são do `security-engineer`, que revalida o delta dele. Não refaço esse parecer.

## Achados
- A1 (recomendado) bin/forge-status:148 · o status mostra a parte da máquina pelo teto_adaptativo (nproc) e diz em projetos() que a calcula como o MP3; com teto_agentes nos ativos, mostra "de 2" com o hook dando 6. Sugestão: usar a mesma soma (teto_configurado) no status.
- A2 (recomendado) docs/hooks.md:120 · o `peso` ainda diz "a parte deste no teto adaptativo da máquina"; com teto_agentes em todos os ativos e memória medida, a base passa a ser a soma dos teto_agentes. Sugestão: uma frase sobre a soma.

## Sondas

## Parecer
Aprovado. Com a memória medida e todos os ativos com `teto_agentes`, o total da máquina passa a ser a soma dos tetos configurados. A divisão por peso continua, e o teste do ataque 1 cai na base e passa no head. O piso de memória, a carga alta, o teto do projeto e o caso sem medida recusam igual a antes. Os 7 mutantes morreram e o CI do head está verde. Os dois achados recomendados não são de controle: são texto e exibição que ficaram com a conta antiga. Viram cartão depois do merge.

Rodada 2 (head 769a2cb9): aprovado. O delta corrige o A1 e o A2 da segurança com o leitor da trava da máquina, numa abertura só. Toda falha dá o total de antes, e a trava de memória e a carga alta seguem intactas. M1 a M10 morreram no log do autor no head, e o CI do head está verde. Sem achado novo; o A1 e o A2 recomendados da rodada 1 seguem como cartão.
