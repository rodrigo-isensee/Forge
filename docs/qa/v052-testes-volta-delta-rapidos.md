---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-volta-delta-rapidos
commit: db2c5ac18dd72c3c10cc8ce3ab10c04af9993f86
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, testes da volta por delta num fork (PR 2088)

## Rodada 2: revalidação por delta (E900.1773)

Aprovado. Delta `b1283171379e0b7ff0d1dafbbfac9002d5d59107..db2c5ac18dd72c3c10cc8ce3ab10c04af9993f86` (3 commits, só `tests/` e `docs/engineering/`). O bloqueante da rodada 1 está resolvido, com a mutação das specs provada no CI.

- ci: db2c5ac18dd72c3c10cc8ce3ab10c04af9993f86 verde

## Achados
- A1 (recomendado) tests/test_apoio_forge_check_fork.py:77 · por leitura: o teste substitui `_PROPRIAS`, e nenhum outro guarda o valor real; voltar a só `bin/` e `hooks/` não derrubaria teste, e o filho herdaria de novo os módulos de `tests/`.

## Sondas
- S1 · módulo de `tests/` carregado no pai, com o valor real de `_PROPRIAS` · espera: ausente no filho, sem caminho do repositório no `sys.path` · obtido: ausente, lista de caminhos do repositório vazia
- S2 · `--help` e comando inexistente no `forge-check` real, por fork e por processo novo · espera: mesmo código e mesmas saídas · obtido: 0 e 0, 2 e 2, saídas iguais

## Apontamentos da rodada 1
| Apontamento | Situação | Prova |
|---|---|---|
| A1 (bloqueante): 87 mutantes do conjunto não rodados | resolvido | rodada 53238992123 do CI (PR 2095, fechado sem juntar): 132 mutantes das 21 specs, 132 mortos; com os 3 da `conferente-c1-2` da rodada 1, as 22 specs |
| A2: filho herda o `sys.path` do pai | resolvido | `sys.path` de interpretador novo mais o `PYTHONPATH` dado; AP4, AP15 e AP16 mortos; S1 |
| A3: 6 de 10 mutantes manuais vivos no apoio | resolvido | os 6 casos agora são AP1, AP7, AP2, AP5, AP6 e AP8, mortos no CI |
| A4: catraca vermelha pelo item `volta` fora da lista | resolvido | `volta` de volta ao laço; `catraca` e `catraca (conferência)` verdes no head |
| A5: documento de testes lentos desatualizado | resolvido | tabela e seção "Corte 4" em `docs/engineering/testes-mais-lentos.md` |

## Conferência da prova de mutação no CI
- Conferidos os registros dos 22 jobs de mutação da rodada 53238992123, sem repetir execução: 132 linhas `morreu` nas 21 specs, nenhuma `sobreviveu` ou sem veredito; cada registro diz "todos os mutantes entram" e `rev=92e4e9c79c19`. Um erro do teste contado como morte nas 21 (VA-M7).
- O head do PR 2095 (`37c2849a418842462b7bb3d2b08148ca0db33e19`) é este head mais uma linha acrescentada em cada uma das 21 specs, e nada mais.
- A rodada correu sobre o merge com a develop em `c5ed6a38467e`, que é a develop no momento deste parecer; `git merge-tree` sem conflito.
- Correção da rodada 1: os "90 mutantes" eram os que passam pelo apoio de fork; o total das 22 specs é 135.

## Limpeza do filho e o que ele deixa de herdar
- Módulos: sai tudo o que veio do repositório, inclusive pacote sem `__init__` (AP14).
- `sys.path`: o de `python -I`, com a pasta do script e o `PYTHONPATH` dado. Sem o site do usuário, o que só pode fazer o teste falhar a mais, nunca a menos; o `forge-check` usa a biblioteca padrão.
- `atexit` e `weakref.finalize`: o filho descarta os do pai e roda só os do script (AP10 a AP13). O que o `os._exit` ainda pula está escrito no próprio apoio; `bin/forge-check` não usa `atexit`, `weakref`, `threading` nem `logging`.
- Segue herdando troca do pai na biblioteca padrão, declarado no apoio.

## Algum teste ficou mais fraco
Não. `test_volta_por_delta` não muda no delta. Em `test_suite_partes`, o caso `volta` voltou à lista e ganhou `run.assert_not_called()`, além do `fork.assert_called_once()`. `test_apoio_forge_check_fork` só ganhou testes. Nenhum arquivo de `bin/`, `hooks/`, `.githooks/` nem `tests/catraca.py` mudou.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CT-1 cobertura mantida (E900.1710) | 22 specs no CI e na rodada 1 | 135 mutantes | passou: 135 mortos |
| CT-2 testes do módulo verdes, nenhum pulado | partes da suíte e `teto de pulados` no CI do head | apoio novo | passou |
| CT-3 ganho de tempo | medida da rodada 1 (27% de CPU); o corpo do PR já diz 27% | CPU dos filhos | passou; a medida do autor após o ajuste do filho não foi repetida |
| CT-4 nenhum controle mais fraco | leitura do delta | controles | passou |
| CT-5 apoio igual ao processo novo | `IgualAoScript`, `IgualAoProcessoNovo`, S1 e S2 | módulos, caminho, saídas, limpeza | passou; A1 |

Permissões e acessibilidade: não se aplicam (só código de teste). O delta foi lido por `git diff` entre os dois heads.

## Execução local
- `ForgeCheckSemRecompilarNosModulosLentos`: 2 testes, `OK`.
- Os 5 testes de `test_apoio_forge_check_fork` passam no head (coluna `H` abaixo). Nenhuma suíte nem mutação rodou nesta máquina.

Vermelho antes do verde (`bin/forge-testes --vermelho b128317... --modulos test_apoio_forge_check_fork`):

```
vermelho: base=b1283171379e head=db2c5ac18dd7 módulos=test_apoio_forge_check_fork (restrito por --modulos)
revertidos à base: docs/engineering/testes-mais-lentos.md, tests/apoio_forge_check_fork.py
mantidos no HEAD: tests/mutantes/v052-testes-volta-delta-rapidos.json, tests/test_apoio_forge_check_fork.py, tests/test_suite_partes.py
IgualAoProcessoNovo.test_a_carga_nao_deixa_modulo_nem_caminho_no_pai · H=ok · B=ok · não prova (passa na base)
IgualAoProcessoNovo.test_a_saida_roda_a_limpeza_do_script_e_nunca_a_do_pai · H=ok · B=falha · prova (asserção)
IgualAoProcessoNovo.test_o_filho_nao_herda_modulo_caminho_nem_variavel_do_pai · H=ok · B=falha · prova (asserção)
IgualAoProcessoNovo.test_o_pacote_sem_init_do_repositorio_tambem_sai · H=ok · B=falha · prova (asserção)
IgualAoScript.test_saida_codigo_ambiente_e_excecao_de_cada_chamada · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=2; prova (asserção)=3
```

Os dois que passam na base guardam comportamento que ela já tinha; o primeiro é morto por AP6 e AP7.

Mutantes do pedido (`tests/mutantes/v052-testes-volta-delta-rapidos.json`, registro do job de mutação do CI):

```
forge-mutante: pedido=v052-testes-volta-delta-rapidos rev=92e4e9c79c19 spec=53465ef66673eff7ec92d304f20ed246dad9b4ed5ecd9ab315d8a0f68ab41403
AP1 a AP10 · morreu
AP11 · morreu · (erro) o teste declarado deu erro sob o mutante e passa sem ele
AP12 a AP16 · morreu
```

## Rodada 1 (E900.1710), head b1283171379e0b7ff0d1dafbbfac9002d5d59107: reprovado
Registro da rodada anterior, mantido como foi; os apontamentos e as sondas dela estão em texto corrido para não se confundirem com os desta rodada.

Reprovada por falta de prova, não por defeito achado no código: do conjunto de mutação rodou 1 spec (`conferente-c1-2`), com 3 mutantes, os 3 mortos.

Apontamentos daquela rodada:
1. A1, bloqueante, `tests/test_volta_por_delta.py:105`: requisito E900.1710; 87 dos 90 mutantes (21 das 22 specs) não rodaram, recusados por CPU estrangulada no container; a cobertura mantida não estava provada.
2. A2, recomendado, `tests/apoio_forge_check_fork.py:57`: o filho herdava o `sys.path` do processo do teste (menos a posição 0).
3. A3, recomendado, `tests/test_apoio_forge_check_fork.py:29`: sem os `_esquecer_modulos`, o `environ.clear`, o `__main__` novo, a volta do `sys.path` do pai ou o fim de linha, o teste seguia verde.
4. A4, recomendado, `tests/test_suite_partes.py:1329`: catraca (conferência) vermelha pelo item `volta` fora da lista percorrida.
5. A5, recomendado, `docs/engineering/testes-mais-lentos.md:31`: texto desatualizado.

Sondas daquela rodada: entrada a mais no `sys.path` do pai aparecia no filho; `PYTHONPATH` do `env` era ignorado pelo filho.

| Critério | Resultado na rodada 1 |
|---|---|
| CT-1 cobertura mantida | não provado: 3 mortos, 87 não rodados |
| CT-2 118 testes verdes, nenhum pulado | passou |
| CT-3 ganho perto de 35% | parcial: 27% de CPU |
| CT-4 nenhum controle mais fraco | sem arquivo de controle mudado |
| CT-5 apoio igual ao script real | diferenças nas duas sondas |

Mutação do conjunto naquela rodada: a primeira passada saiu toda recusada (`rc=1`), e o laço seguinte repetiu cada spec por 1 h 40 sem obter a vez. Nenhuma variável de escape da medida foi usada.

Mutação manual do apoio (10 trocas numa cópia descartável): morreram 4 (`tempdir`, `sys.path[0]`, `chdir`, código de exceção); sobreviveram 6.

Tempo (Python 3.14, 4 CPUs, 118 testes e `OK`):

| Ordem | Lado | Parede | CPU dos filhos | Períodos estrangulados |
|---|---|---|---|---|
| 1 | head | 145,6 s | 45,4 s | 1456/1456 |
| 2 | base | 300,4 s | 66,8 s | 3004/3004 |
| 3 | base | 321,7 s | 63,2 s | 3217/3217 |
| 4 | head | 258,2 s | 49,2 s | 2582/2582 |

CPU média: 65,0 s na base e 47,3 s no head. No CI (parte 9/10), 59,0 s contra 60,9 s, o que não confirma nem nega o ganho.
