---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-plano-fixtures
commit: 746243db5141a775040af96e266b23c48663dadc
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-31
---
# QA: v052 E900.1543, PR 2063 (a fixture mudada leva ao plano local quem a lê)

Reprovado por um defeito: com a fixture no diff, o `--afetados` pode rodar menos testes do que rodava antes.

afrouxamento real: sim, só no filtro local do autor (`--afetados`): um diff com fixture pode passar do limite e perder módulos que antes rodavam, inclusive `test_forge` e os oráculos. O CI do PR, a catraca e o plano do diff sem opção não mudam.

Para aprovar, muda uma coisa: os leitores da fixture não podem empurrar para o corte um plano que sem eles cabia no limite (entram só no espaço que sobra), com teste desse caso. Os recomendados não seguram o PR.

- CI da rodada 1 (c48b70c061e437ce03efe214afa463fe4bc665af): verde
  (jobs de teste, mutação, instalação e catraca concluídos e verdes; os status `pareceres`, `parecer-seguranca` e `bateria (espera parecer)` dependem dos pareceres e ficaram de fora)

## Rodada 1: achados
- A1 (bloqueante) bin/forge-testes:2041 · os leitores da fixture contam no limite e disparam o corte: `bin/forge-pesado` + fixture de conformidade roda, na base, 6 módulos sem corte; no PR corta e perde test_forge, test_indice_forge e os 2 oráculos. O PR diz que só acrescenta.
- A2 (recomendado) bin/forge-testes:826 · teste com expressão de centenas de termos (soma de 350 textos seguida de atributo) derruba o plano com RecursionError sem tratamento (rc=1), em vez de o módulo entrar. A árvore de hoje tem profundidade 22.
- A3 (recomendado) bin/forge-testes:1135 · no plano cortado a leitura das fixtures roda de novo a cada plano (até 3 vezes): hook + fixture foi de 7,4 s na base para 26,8 s no PR, não os uns 8 s declarados.
- A4 (recomendado) bin/forge-testes:806 · caminho montado com `parents[1]` ou `os.path.join` não é reconhecido, e o leitor fica fora sem aviso próprio. Nenhum teste de hoje lê fixture assim.

## Rodada 1: sondas
- S1 · fixture mudada, `--afetados` · espera: traz o leitor · obtido: traz o leitor
- S2 · fixture nova, sem versionar · espera: traz o leitor · obtido: traz o leitor
- S3 · fixture apagada, `--afetados` · espera: traz o leitor · obtido: traz o leitor
- S4 · fixture renomeada · espera: traz o leitor · obtido: traz o leitor
- S5 · arquivo de subpasta sem leitor, `--afetados` · espera: 0 módulos e aviso · obtido: "nenhum teste o lê; fica para o CI"
- S6 · fixture mudada, nova, apagada ou renomeada, plano do diff sem opção · espera: suíte completa · obtido: suíte completa
- S7 · caminho pedido de fixture apagada · espera: suíte completa, como antes · obtido: suíte completa
- S8 · caminho em partes, variável, `*args`, número, `None`, bytes, `[` e nome atribuído a si mesmo · espera: sem estouro · obtido: rc=0, leitor listado
- S9 · leitor com 998 testes e outro com 3 · espera: corte no teto · obtido: entra o de 998, o de 3 fica para o CI
- S10 · leitor com 1001 testes e outro com 3 · espera: corte no teto · obtido: entra o de 3, o de 1001 fica para o CI
- S11 · arquivo citado por teste de 700 + fixture lida por teste de 400 · espera: os 700 seguem no plano · obtido: base roda o de 700; PR o corta e roda só o de 400
- S12 · `bin/forge-pesado` + fixture de conformidade, árvore real, base e PR · espera: PR contém os módulos da base · obtido: PR perde test_forge, test_indice_forge, test_oraculo_sempre_atual e test_oraculo_v047

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Fixture mudada, nova, apagada e renomeada trazem o leitor | S1 a S4 | arquivo ausente do disco | passou |
| Sem leitor, o aviso | S5 | zero leitor | passou |
| Caminho em partes ou com variável não estoura | S8, A2 | expressão muito funda | passou nas formas de caminho; estoura só na expressão de centenas de termos (A2) |
| O teto do plano segue valendo, sem tirar o que já rodava | S9 a S12 | limite de 1.000 | o teto vale; falhou em não tirar o que já rodava (A1) |
| Plano do diff sem opção não muda para fixture | S6 | suíte completa | passou |

## Cenários e resultado real
Sondas em repositório descartável e na árvore real, sempre com `--listar`: S1 a S10 com o `bin/forge-testes` do head; S11 e S12 com o da base (5f1056e9) e o do head lado a lado.

Módulo do item: `python3 -m unittest tests.test_testes_plano_fixtures`, 12 testes, OK. A suíte inteira não foi rodada aqui; vale o CI do head.

Vermelho antes do verde (`bin/forge-testes --vermelho 5f1056e9489417c8856247a799b06b75f5215c28 --modulos test_testes_plano_fixtures`):

```
vermelho: base=5f1056e94894 head=c48b70c061e4 módulos=test_testes_plano_fixtures (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v052-testes-plano-fixtures.md
contagem: não prova (passa na base)=3; prova (API ausente)=3; prova (asserção)=6
```

Mutação: `bin/forge-mutante --cobertura --base 5f1056e9489417c8856247a799b06b75f5215c28` saiu com rc=0. A rodada não foi feita aqui; valem os 4 checks "mutação (specs do diff)" verdes neste head. O log deles não foi lido.

Amostra do relato do autor:
- leitores por fixture de hook: medi de 8 a 13 (o relato diz de 7 a 12), com 396 a 545 testes na união por pasta;
- 8 arquivos sem leitor, em `tests/bancada/`, `tests/comparar/` e `tests/provas/`: confere;
- custo só da fixture: 0,8 s na base e 7,8 s no PR; com o corte, ver A3;
- "plano idêntico nos PRs sem fixture": pelo código, sem fixture a leitura devolve vazio antes de abrir os testes; os 40 PRs não foram repetidos;
- "a mudança só acrescenta módulos" e "não tiram a vaga de ninguém": não confere (A1).

Não testado: os 10 PRs com fixture da amostra do autor; outra versão de Python além da local; acessibilidade e E2E (não há interface).

## Rodada 2: revalidação de c48b70c06 até af1342f67

Reprovado no `af1342f67`: A1, A2 e A3 estão fechados, mas o conserto de A2 deixou a guarda do laço de importação sem prova, e o CI do head está vermelho por isso (A5).

afrouxamento real: não no plano local (nos casos medidos nenhum módulo da base saiu) nem no CI, na catraca ou no plano do diff sem opção. No `af1342f67`, um teste perdeu a força de prova (A5).

CI lido no `af1342f67` pelos check-runs: as 10 partes da suíte, `bateria (python 3.14)`, instalação, catraca, teto de pulados e 5 specs de mutação concluídos com sucesso; `mutação (specs do diff) (tests/mutantes/v052-testes-plano-fixtures-2.json)` e o agregado `bateria` falharam.

Durante esta rodada o head do PR passou a `746243db5141a775040af96e266b23c48663dadc` (um commit, uma linha em `tests/test_testes_plano_fixtures.py`, para A5). Este parecer não o julga.

## Rodada 2: achados
- A4 (recomendado) bin/forge-testes:806 · caminho montado com `parents[1]` ou `os.path.join` segue sem ser reconhecido; o PR o declara como limite. Nenhum teste achado lê fixture assim. Vira cartão.
- A5 (bloqueante) tests/test_testes_plano_fixtures.py:89 · sem a guarda `if modulo in prontos` o laço vira RecursionError, agora engolido, e o teste segue verde: o mutante dela sobrevive no CI (bin/forge-testes:834). Falta afirmar que o módulo do laço que não lê a fixture fica fora.

## Rodada 2: sondas
- S13 · os casos S1 a S10, repetidos no head · espera: como na rodada 1, sem estouro · obtido: igual; com expressão de 400 a 3000 termos o módulo entra, rc=0
- S14 · caso do S11, base e head · espera: os 700 seguem no plano · obtido: base e head rodam o de 700; o de 400 fica para o CI
- S15 · `bin/forge-pesado`, dois scripts de `scripts/`, `bin/forge-vigiar-ci` e `CONTRIBUTING.md`, cada um com 2 fixtures, base e head · espera: head contém a base · obtido: nenhum módulo perdido
- S16 · cada um dos 18 hooks com uma fixture da pasta dele, base e head · espera: head contém a base · obtido: nenhum módulo perdido
- S17 · plano que só cabe pela folga das varreduras, com módulo de `COBRE` e leitor de fixture · espera: nada do que cabia sai · obtido: os 1004 testes seguem; só o leitor fica para o CI
- S18 · dois módulos que se importam, head e cópia sem a guarda do laço · espera: o teste distingue · obtido: head lê os dois; a cópia devolve os dois como não lidos, e eles entram do mesmo jeito

## Achado por achado
| Achado | Situação | Evidência |
|---|---|---|
| A1 plano que cabia era cortado | fechado | S14 a S17; teste novo do caso, vermelho em c48b70c06 |
| A2 RecursionError | fechado | S13; teste novo, vermelho em c48b70c06 |
| A3 leitura repetida | fechado | a leitura roda 1 vez (perfil: `caminhos_lidos` com 1 chamada); tempo abaixo |
| A4 `parents[1]` e `os.path.join` | aberto, declarado no corpo | baixo, recomendado |

Tempo do `--afetados --listar`, `hooks/conformidade.py` + fixture de conformidade:

| | base 5f1056e9 | reprovado c48b70c0 (rodada 1) | af1342f67 |
|---|---|---|---|
| medidas | 6,6 s, 6,0 s, 6,4 s | 26,8 s | 24,4 s (sob carga), 12,7 s, 13,1 s |

Só a fixture: 7,4 a 7,9 s no head (base 0,5 s, sem módulo). Carga em `/sys/fs/cgroup/cpu.stat` (`throttled_usec`): +49 s na janela da primeira medida (24,4 s) e +4,9 s na janela das duas seguintes.

## Critério → teste → resultado (rodada 2)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Fixture mudada, nova, apagada e renomeada trazem o leitor | S13 | arquivo ausente do disco | passou |
| Expressão funda não derruba o plano | `test_expressao_funda_demais_entra_com_quem_importa_dela`, S13 | 400 a 3000 termos | passou |
| O plano que cabia fica inteiro | `test_plano_que_cabia_nao_perde_modulo_para_os_leitores_da_fixture`, S14 a S17 | limite de 1.000 | passou |
| Módulos que se importam não travam o plano | `test_modulos_que_se_importam_nao_travam_o_plano`, S18 | laço de importação | falhou: o teste não prova a guarda (A5) |

## Provas da rodada 2
Módulo do item no head: `python3 -m unittest tests.test_testes_plano_fixtures`, 16 testes, OK.

`bin/forge-testes --vermelho c48b70c061e437ce03efe214afa463fe4bc665af --modulos test_testes_plano_fixtures` (b5df3bfba é o commit local do parecer sobre o af1342f67):

```
vermelho: base=c48b70c061e4 head=b5df3bfba4a0 módulos=test_testes_plano_fixtures (restrito por --modulos)
prova (exceção): test_expressao_funda_demais_entra_com_quem_importa_dela
prova (asserção): test_nome_com_colchetes_lido_por_caminho_literal_acha_o_leitor, test_plano_que_cabia_nao_perde_modulo_para_os_leitores_da_fixture
prova (API ausente): test_o_corte_nao_le_os_testes_de_novo
contagem: não prova (passa na base)=12; prova (API ausente)=1; prova (asserção)=2; prova (exceção)=1
```

Mutação: `bin/forge-mutante --cobertura --base 5f1056e9489417c8856247a799b06b75f5215c28` não listou linha sem mutante. A rodada não foi feita aqui; vale o CI do `af1342f67`, cujo log da spec 2 foi lido: um sobrevivente, o da guarda do laço em `bin/forge-testes:834` (A5).

Não testado nesta rodada: os PRs da amostra do autor, a varredura dele sobre 218 arquivos, outra versão de Python além da local, acessibilidade e E2E (não há interface). O head `746243db5` não foi testado.

## Rodada 3: revalidação de af1342f67 até 746243db5

Aprovado no `746243db5`: A5 está fechado e o delta (uma linha de teste) não trouxe defeito. Fica aberto só A4, baixo e declarado no corpo do PR.

afrouxamento real: não. O delta só acrescenta uma asserção; `bin/forge-testes` é o mesmo do `af1342f67`, e a prova perdida na rodada 2 voltou.

- ci: 746243db5141a775040af96e266b23c48663dadc verde

Estado lido em `gh pr checks 2063` (head conferido em `gh pr view`): as 10 partes da suíte, as 6 specs de mutação, `bateria (python 3.14)`, instalação, catraca e teto de pulados passaram; os pulados são os jobs de push na develop e a cobertura informativa. No log do job da spec `tests/mutantes/v052-testes-plano-fixtures-2.json`, o mutante da guarda em `bin/forge-testes:834` consta como morto.

## Achados
- A4 (recomendado) bin/forge-testes:806 · caminho montado com `parents[1]` ou `os.path.join` segue sem ser reconhecido; o PR o declara como limite. Nenhum teste achado lê fixture assim. Vira cartão.

## Sondas
- S19 · cópia descartável do head sem a guarda do laço, só `test_modulos_que_se_importam_nao_travam_o_plano` · espera: falhar · obtido: falha na asserção nova (`True is not false`), rc=1, 0,4 s
- S20 · a mesma guarda tirada, módulo de teste inteiro · espera: o módulo terminar reprovando · obtido: sem resultado depois de mais de 7 min, com 611 MB de memória; só o teste alvo, isolado, dá a resposta

## Achado por achado (rodada 3)
| Achado | Situação | Evidência |
|---|---|---|
| A5 guarda do laço sem prova | fechado | S19; `tests/test_testes_plano_fixtures.py:90`; spec 2 verde no CI |
| A4 `parents[1]` e `os.path.join` | aberto, declarado no corpo | baixo, recomendado; o delta não o toca |

## Critério → teste → resultado (rodada 3)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Módulos que se importam não travam o plano | `test_modulos_que_se_importam_nao_travam_o_plano`, S19 | laço de importação | passou com a guarda e falha sem ela |

## Provas da rodada 3
Módulo do item no head, com a guarda: `python3 -m unittest tests.test_testes_plano_fixtures`, 16 testes, OK (27,6 s).

Sem a guarda (removida à mão), teste alvo:

```
AssertionError: True is not false
Ran 1 test in 0.407s
FAILED (failures=1)
```

Depois da prova, a cópia voltou ao head: `git status` vazio e o blob de `bin/forge-testes` igual ao de `HEAD` (25936df95baa).

`--vermelho` não se aplica ao delta, que não muda código: a prova é a remoção da guarda. As medidas das rodadas 1 e 2 valem e não foram refeitas.
