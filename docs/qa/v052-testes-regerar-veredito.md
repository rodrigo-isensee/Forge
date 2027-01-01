---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-regerar-veredito
commit: 5cfc9d157a8ec79fca9165dd6a62816c3733d794
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2027-01-01
---
# QA: v052, E900.1667 (QA da E900.1634, PR 2082)

## 1.ª rodada (head d39b926f, reprovado)

Reprovado por um defeito: num repositório com um arquivo versionado de nome fora de UTF-8, limpo, o `--regerar` passa de saída 0 (na develop) para traceback com saída 1, que o contrato lê como gerador vermelho.

### Achados da 1.ª rodada

- A1 (bloqueante) bin/forge-testes:1842 · o `ls-files -v -z` traz todo arquivo versionado e `git()` decodifica em UTF-8 estrito: um nome fora de UTF-8, limpo, dá UnicodeDecodeError e saída 1; na develop dá 0. Decodificar como `os.fsdecode` e testar com esse nome.
- A2 (recomendado) bin/forge-testes:1853 · com `.git/hooks` como link para pasta com módulos Python, o `__pycache__` criado durante o gerador dá saída 2 (develop: 0), contra o texto "só o __pycache__ fica de fora". Deixar o bytecode fora também na pasta real.
- A3 (recomendado) bin/forge-testes:1880 · gerador que chama `sys.exit` ao carregar escapa do `except Exception`: saída 0 sem nenhuma linha, como na develop. Tratar `SystemExit` como gerador que não carrega.
- A4 (recomendado) bin/forge-testes:1882 · a mensagem "não carrega" cita o caminho relativo `scripts/gerar-derivados.py`, mas o arquivo carregado é o da cópia da ferramenta, e ela não diz o que fazer. Citar o caminho de fato carregado e o próximo passo.

### Sondas da 1.ª rodada

- S1 · arquivo versionado e limpo com nome em latin-1, `--regerar --base develop` · espera: saída 0, como na develop · obtido: develop 0; head 1 com UnicodeDecodeError
- S2 · repositório limpo, sem nada estranho · espera: igual à develop · obtido: 0 e 0
- S3 · sparse-checkout com caminhos fora do cone · espera: igual à develop · obtido: 0 e 0
- S4 · merge com conflito em aberto · espera: igual à develop · obtido: 0 e 0
- S5 · `.git/hooks` como link para pasta com módulo que o gerador importa · espera: 0 (bytecode fora) · obtido: develop 0; head 2 listando o `__pycache__`
- S6 · gerador da cópia com `raise SystemExit(0)` · espera: 2 com a causa · obtido: develop 0; head 0, sem saída

### Plano de testes
- Caminho feliz e igualdade com a develop: repositório limpo, sparse, conflito (S2 a S4).
- Bordas: nome fora de UTF-8, nome com caractere de controle, link na pasta de hooks, `config.worktree`, arquivo escondido do índice.
- Erros: gerador que não carrega, falha do `rev-parse`, gerador que encerra o processo.
- Permissões: pasta de hooks sem permissão de entrar (só por erro simulado: a máquina roda como root).
- Acessibilidade: n/a (ferramenta de linha de comando).

### Critério → teste → resultado da 1.ª rodada
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Repositório comum dá o mesmo resultado da develop | S1 a S4 | nome do arquivo | falhou (A1) |
| Cada mensagem nova diz a causa e o que fazer, sem mandar desfazer mudança alheia | `test_mensagem_da_escrita_diz_as_causas_e_manda_conferir_antes`, `test_gerador_unico_que_nao_carrega_sai_2_com_a_causa`, leitura | outro processo | passou na mensagem da escrita; ressalva A4 |
| Nada recusado na develop passa a ser aceito | classe `Regerar` e leitura do diff | link de hooks, arquivo ausente | ressalva no relatório |
| Nenhum teste deixa de rodar | leitura do diff dos testes: nenhum teste removido nem pulado | n/a | passou |
| `--regerar` vê config.worktree, arquivo escondido e pasta real dos hooks | testes novos da classe `Regerar` | permissão | passou |
| Termos neutros no repositório público | leitura do diff | n/a | passou |

### Cenários e resultado real da 1.ª rodada

- **Borda de afrouxamento:** um caso de borda, sem mudança de conteúdo de arquivo, descrito no relatório a quem delegou; não bloqueia. Nenhum teste deixa de rodar. A asserção que esperava 0 com a pasta de hooks sendo link passou a esperar 2, mais estrita. A guarda `lexists` saiu com isenção declarada; o comportamento está coberto pelos mutantes RG3 e RV6.
- **Testes do diff:** a suíte inteira não rodou aqui. Classe `tests.test_testes_tocados.Regerar`: 30 testes, OK, no head.
- **Vermelho, `forge-testes --vermelho d7b2e862 --modulos test_testes_tocados`:** sem veredito (o módulo passa do prazo de 600 s nas duas cópias; saída 2). Não vale como vermelho.
- **Vermelho da classe `Regerar` numa cópia do head com o `bin/forge-testes` da base:** `Ran 30 tests`, `FAILED (failures=24, errors=3)`. Caem os testes novos do gerador que não carrega, da pasta de hooks por link, do índice que esconde, do `config.worktree`, da permissão, do nome com controle e da mensagem. `test_rev_parse_que_falha_sai_2` já passa na base: trava comportamento anterior (mutante RV13).
- **Cobertura, `forge-mutante --cobertura --base d7b2e862`:** saída 0; toda condição mudada tem mutante, e há uma isenta.
- **Mutação, pelo CI no head:** RV1 a RV13, RG1 a RG8 e G9 a G16 morreram; nenhum sobrevivente.
- **CI no head:** as 10 partes da suíte, a instalação, a mutação e a catraca passaram. O status `parecer-seguranca` está vermelho e os que esperam parecer estão pendentes; por isso a linha `ci:` não é gravada.
- **Não verificado:** permissão de arquivo sem root.
- A repetição da classe achada em `achados-recorrentes.md` não foi registrada neste commit, por ordem de quem delegou.

## 2.ª rodada (head 2b9b7e690, reprovado)

Reprovado na revalidação: o conserto redefine uma constante que o plano de testes já usava, `--listar` e `--afetados` passam a cair quando não há teste a rodar, e o CI do head está vermelho. O defeito da 1.ª rodada está fechado.

afrouxamento real: não

## Achados da 2.ª rodada

- A5 (bloqueante) bin/forge-testes:1825 · a nova tupla `SEM_ARQUIVO` redefine o texto de mesmo nome da linha 1049: `motivo_sem_teste` cai com TypeError e a nota imprime a tupla; 8 testes falham no head e passam em d39b926f. Dar outro nome à tupla.
- A2 (recomendado) bin/forge-testes:1871 · segue aberto: com `.git/hooks` como link para pasta com módulos Python, o `__pycache__` criado durante o gerador dá saída 2 (develop: 0). Deixar o bytecode fora também na pasta real.
- A6 (recomendado) bin/forge-testes:2244 · com o stdout fechado, `sys.stdout` é None e o `reconfigure` novo dá AttributeError e saída 1 antes de qualquer comando; na base e em d39b926f a saída é 0. Reconfigurar só quando houver stdout.

## Sondas da 2.ª rodada

- S7 · `--listar --base develop` com o stdout fechado · espera: saída 0, como na base · obtido: base 0; d39b926f 0; head 1 com AttributeError
- S8 · gerador marca `assume-unchanged` ou `skip-worktree` em arquivo já alterado ou apagado · espera: 2, como na base · obtido: base 2; d39b926f 0; head 2
- S9 · gerador marca arquivo já alterado e adicionado ao índice · espera: nunca mais fraco que a base · obtido: base 0; head 2
- S10 · gerador tira a marca de arquivo alterado · espera: 2, como na base · obtido: base 2; head 2
- S11 · gerador resolve conflito só no índice · espera: nunca mais fraco que a base · obtido: base 0; head 2

### Achados da 1.ª rodada, na revalidação
| Achado | Estado no head 2b9b7e690 |
|---|---|
| A1, nome fora de UTF-8 | fechado: versionado e limpo sai 0, como na base |
| A2, `__pycache__` na pasta de hooks por link | aberto (repetido no bloco desta rodada) |
| A3, gerador que chama `sys.exit` ao carregar | fechado: saída 2 com a causa |
| A4, mensagem "não carrega" | fechado: cita o arquivo carregado e o próximo passo |

### Critério → teste → resultado da 2.ª rodada
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Repositório comum dá o mesmo resultado da base | S8 a S11, `test_nome_fora_de_utf8_nao_derruba` | nome do arquivo, índice | passou |
| Cada mensagem nova diz a causa e o que fazer | testes da mensagem e do gerador que não carrega | outro processo | passou |
| Nada recusado na base passa a ser aceito | classe `Regerar` e sondas de índice | marca no índice | passou |
| Os comandos vizinhos seguem como na base | testes do plano, do pre-push e do semáforo; S7 | nada a rodar, stdout fechado | falhou (A5, A6) |
| Nenhum teste deixa de rodar | leitura do diff dos testes | n/a | passou |
| `--regerar` vê config.worktree, arquivo escondido e pasta real dos hooks | classe `Regerar` | permissão | passou |
| Termos neutros no repositório público | leitura do diff | n/a | passou |

### Cenários e resultado real da 2.ª rodada

- **Marca no índice:** nas duas marcas, sobre arquivo alterado ou apagado, o head volta a sair 2. Nos casos só de índice que sondei (pôr e tirar marca, adicionar, retirar, trocar modo e conteúdo, commit, conflito), nenhum que a base recusava passa no head.
- **Testes do diff:** classe `Regerar`, 36 testes, OK no head. A suíte inteira não rodou aqui, nem o módulo inteiro.
- **Vermelho dos testes novos** (classe `Regerar` numa cópia do head com o `bin/forge-testes` de d39b926f): `Ran 36 tests`, `FAILED (failures=10, errors=1)`. Caem os da marca sobre arquivo alterado, do gerador que não carrega, do nome fora de UTF-8 e da falta de permissão. `--vermelho` do módulo não foi rodado, por ordem de quem delegou.
- **Defeito A5:** 8 testes (nas classes `ExecucaoAfetados`, `MotivoDoNadaARodar`, `PeloComando`, `PrePushSemaforo` e `PrePushAfetados`) falham no head e passam numa cópia de d39b926f. Reprodução: `python3 -m unittest tests.test_testes_diz_a_causa.MotivoDoNadaARodar`.
- **Cobertura, `forge-mutante --cobertura --base d39b926f`:** saída 0.
- **Mutação, pelo CI no head:** as 4 specs do diff passaram.
- **CI no head:** vermelho. Falham as partes 1, 2, 4, 5 e 10 da suíte e a `bateria`; por isso a linha `ci:` não é gravada.

## 3.ª rodada (head 5cfc9d157, aprovado)

Aprovado: o defeito que barrou a 2.ª rodada está fechado e o delta (um commit: a tupla ganhou nome próprio, e as specs de mutantes acompanham) não trouxe defeito novo. Os dois recomendados seguem abertos e, segundo quem delegou, já estão em ideias.

- ci: 5cfc9d157a8ec79fca9165dd6a62816c3733d794 verde

afrouxamento real: não

## Achados

- A2 (recomendado) bin/forge-testes:1871 · segue aberto: com `.git/hooks` como link para pasta com módulos Python, o `__pycache__` criado durante o gerador dá saída 2 (develop: 0). Deixar o bytecode fora também na pasta real.
- A6 (recomendado) bin/forge-testes:2244 · segue aberto: com o stdout fechado, o `reconfigure` dá AttributeError e saída 1 antes de qualquer comando (na base, 0). Reconfigurar só quando houver stdout.

## Sondas

- S12 · `--listar --base origin/develop` com o stdout fechado, no head novo · espera: saída 0, como na base · obtido: saída 1 com AttributeError (A6)
- S13 · `--listar` com a base no próprio head (nada a rodar) · espera: a nota do plano, sem traceback · obtido: "nada alterado; nada a rodar."
- S14 · nomes de topo definidos duas vezes em `bin/forge-testes` (a classe do defeito da 2.ª rodada) · espera: nenhum · obtido: nenhum

### Achado da 2.ª rodada, na revalidação
| Achado | Estado no head 5cfc9d157 |
|---|---|
| A5, constante redefinida | fechado: `SEM_ARQUIVO` volta a ser só o texto do plano; a tupla é `ERROS_DE_AUSENCIA`, sem uso restante do nome antigo para ela |

### Critério → teste → resultado da 3.ª rodada
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Os comandos vizinhos voltam a funcionar sem teste a rodar | `MotivoDoNadaARodar`, `ExecucaoAfetados`, as duas `PeloComando`, `PrePushAfetados`, `PrePushSemaforo`; S13 | nada a rodar | passou; ressalva A6 |
| `--regerar` segue igual com o nome novo | classe `Regerar` | ausência e falta de permissão | passou |
| Os mutantes seguem apontando a guarda renomeada | as 4 specs do diff, no CI | trecho da spec | passou |
| Nenhum teste deixa de rodar | o delta não toca arquivo de teste; teto de pulados no CI | n/a | passou |
| Termos neutros no repositório público | leitura do delta | n/a | passou |

### Cenários e resultado real da 3.ª rodada

- **Os 8 testes que caíram:** as classes que os contêm rodaram inteiras no head. `tests.test_testes_tocados.ExecucaoAfetados`, as duas `PeloComando`, `PrePushAfetados` e `PrePushSemaforo`: `Ran 81 tests`, OK. `tests.test_testes_diz_a_causa` (módulo) com `tests.test_testes_tocados.Regerar`: `Ran 56 tests`, OK.
- **Vermelho:** o delta não traz teste novo; o vermelho destes é a falha deles no head 2b9b7e690, registrada na 2.ª rodada.
- **Cobertura, `forge-mutante --cobertura --base 2b9b7e690f33e8d43df50d8e1b30207391ab1d43`:** saída 0; a única linha de guarda mudada tem dois mutantes declarados.
- **Mutação:** os 4 jobs das specs do diff passaram no CI do head (o log por mutante não foi lido).
- **CI no head:** partes 1 a 10 da suíte, mutação, instalação, catraca, teto de pulados e verificações longas com `pass`; pendente só `bateria (espera parecer)`.
- **Não verificado:** permissão de arquivo sem root. A suíte inteira não rodou aqui (rodou no CI).
