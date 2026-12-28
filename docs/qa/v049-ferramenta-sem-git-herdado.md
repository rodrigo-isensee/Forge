---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ferramenta-sem-git-herdado
commit: d5b3e0293f2c703c392abbd23f9bfb67b8c76db4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v049, teste não herda o git de quem roda a suíte (PR 1846)

- ci: d5b3e0293f2c703c392abbd23f9bfb67b8c76db4 verde

Lido no `gh pr checks 1846` com o head do PR em d5b3e029: as 10 partes da suíte, instalação, mutação das duas specs do diff e catraca verdes. Pendente só o check que espera o parecer.

afrouxamento real: não. A `sem_manutencao(env)` deixou de tirar do `env` recebido o valor igual ao herdado; em troca, a carga do `ambiente_git` o tira do processo. A diferença só apareceria numa cópia do ambiente feita antes dessa carga: com `GIT_DIR` herdado, o discover do head carregou tudo e nenhum dicionário de módulo ou de classe ficou com o valor (na base, só o da lista `HERDADAS`). Nenhum teste saiu. Os três mutantes antigos foram realinhados ao trecho novo e as duas isenções são de linhas removidas.

## Plano
Obrigações (objetivo do brief e corpo do PR):
- CA-1: o teste rodado com git herdado não toca o repositório de quem chamou, nos modos que o corpo declara protegidos.
- CA-2: os modos que o corpo declara sem proteção se comportam como declarado.
- CA-3: quem fica sem a proteção é reprovado.
- CA-4: o número de testes coletados não cai.

Fora: permissões e acessibilidade (não há interface). Suíte inteira e mutação ficam com o CI.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 | CT-01 sonda por modo | cada variável sozinha e as três juntas | passou |
| CA-2 | CT-02 sonda sem import próprio | modo que não passa pelo `__init__` | passou (igual à base, como declarado) |
| CA-3 | CT-03 módulo novo na conferência de carga | com e sem o `__init__` | passou, com a ressalva abaixo |
| CA-4 | CT-04 coleta na base e no head | n/a | passou |

## Cenários e resultado real
### CT-01 e CT-02: antes e depois
Sonda: módulo novo que faz `git init`, `add` e `commit` numa pasta de teste, sem `env=`, em árvore descartável, com um repositório isca como herdado. Valores: arquivos mudados na isca, somando `GIT_DIR` / `GIT_WORK_TREE` / `GIT_INDEX_FILE` / as três.

| Modo | Base | Head |
|---|---|---|
| `python3 -m unittest tests.<módulo>` | 8 / 0 (rc 1) / 1 / 1 | 0 / 0 / 0 / 0, rc 0 |
| `discover -s tests`, com um vizinho que carrega o `guarda_git` | 8 / 0 (rc 1) / 1 / 1 | 0 / 0 / 0 / 0, rc 0 |
| `suite-paralela` | 0 nos quatro, rc 0 | 0 nos quatro, rc 0 |
| `discover -s tests -p <um módulo>`, sem import próprio | 8 / 0 (rc 1) / 1 / 1 | 8 / 0 (rc 1) / 1 / 1 |
| `python3 tests/x.py`, sem import próprio | 8 / 0 (rc 1) / 1 / 1 | 8 / 0 (rc 1) / 1 / 1 |
| os dois modos acima, com `import ambiente_git` no módulo | 8 / 0 (rc 1) / 1 / 1 | 0 / 0 / 0 / 0, rc 0 |

No `suite-paralela` não há mudança observável nesta sonda: ele passa pelo `.githooks/pre-push` para pegar a trava, e o hook já fazia `unset` das variáveis na base. O `suite-partes` não foi sondado à parte.

### CT-03: recusa
Mesmo código de carga do head, com `GIT_DIR` herdado:

| Módulo novo | Resultado |
|---|---|
| sem import próprio, `__init__` presente | rc 0 (protegido pelo `__init__`) |
| sem import próprio, sem o `__init__` | rc 1, `a_novo carregado com o GIT_DIR herdado` |
| que fica com o `GIT_DIR` na carga, `__init__` presente | rc 1, mesma mensagem |
| qualquer um, `__init__` sem a linha do import | rc 1, `__init__ carregado com o GIT_DIR herdado` |

Ressalva: com o `__init__` presente, o módulo novo sem import próprio não é reprovado, porque já está protegido no modo dirigido. Nos dois modos sem proteção do CT-02 ele segue desprotegido, o que o corpo do PR declara.

### CT-04: coleta
| Modo | Base | Head | Falhas de carga |
|---|---|---|---|
| `discover -s tests` | 13234 | 13237 | 0 |
| `tests.<módulo>` | 13108 | 13111 | 0 |

Nenhum identificador sumiu; os três novos são os testes novos de `tests/test_ambiente_git.py`.

## Vermelho antes do verde
`bin/forge-testes --vermelho 23cffcde --modulos test_ambiente_git` (linhas que não são "passa na base"):

```
base=23cffcdeb762cbe27774871376c813407d3d8668 mb=23cffcdeb762cbe27774871376c813407d3d8668 rev=d5b3e0293f2c703c392abbd23f9bfb67b8c76db4
ModoDirigido.test_modulo_que_fica_com_o_git_herdado_reprova · H=ok · B=erro · prova (exceção)
ModoDirigido.test_todo_modulo_de_tests_carrega_como_tests_modulo · H=erro · B=erro · falha da entrega (regressão ou sem veredito)
RepositorioHerdado.test_a_suite_perde_o_repositorio_herdado_antes_de_lancar_os_processos · H=ok · B=falha · prova (asserção)
RepositorioHerdado.test_chamada_sem_env_nao_grava_na_isca · H=ok · B=falha · prova (asserção)
contagem: falha da entrega (regressão ou sem veredito)=1; não prova (passa na base)=33; prova (asserção)=2; prova (exceção)=1
```

A linha com `H=erro` é o prazo de 120 s da conferência de carga, estourado nesta máquina também na base. O mesmo código de carga, com prazo maior, levou 312 s na base (rc 0), 298 s no head (rc 0) e 287 s no head com `GIT_DIR` herdado (rc 0). O prazo não é do diff, e no CI do mesmo sha a suíte passou.

## Mutantes
Mutação não rodada à mão (é a do CI, verde nas duas specs). `bin/forge-mutante --cobertura --base 23cffcde` listou só a spec editada e as duas isenções, sem linha de guarda descoberta.

## Carga da máquina
4 CPUs de cota, divididas com outras sessões. `cpu.stat` durante a medida de tempo: `usage_usec` 13813089116 para 17379261577, `throttled_usec` 28402868450 para 36386391360.
