---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-sem-rede-l1
commit: 4a036fde7ed1577b2e2ba38318a3afa43a2e27bf
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-01
---
# QA: v052, cópia de trabalho sem rede (corte L1, PR 2090)

Aprovado na revalidação (E900.1754): os quatro achados da rodada anterior estão resolvidos no delta `1caafe32e..4a036fde7`. A rodada anterior segue no fim, sem alteração de conteúdo.

- ci: 4a036fde7ed1577b2e2ba38318a3afa43a2e27bf verde
Lido por `gh pr checks 2090` com o head do PR nesse commit: 34 checks verdes (suíte 1/10 a 10/10 e os jobs de mutação das specs do diff), pendentes só `bateria (espera parecer)` e `pareceres`.

## Achados da rodada anterior, um a um
| Achado | Situação | Prova |
|---|---|---|
| A1: arquivo de outro processo no destino era apagado | resolvido | ensaio real: rc 1, o arquivo fica, com a pasta criada pelo comando ou já existente; `test_arquivo_alheio_que_entra_antes_do_clone_local_fica` cai na base |
| A2: lista esperada do mapa de testes | resolvido | `tests.test_testes_tocados` verde aqui; CI parte 2/10 verde |
| A3: teste antigo recusava a mensagem nova | resolvido | `Cria.test_clone_que_falha_sai_1_antes_de_procurar_a_base` verde aqui (a mensagem mudou, o teste não); CI parte 8/10 verde |
| A4: sem rede, a saída dizia que a branch existia no remoto | resolvido | ensaio real: "já existe na base de objetos (sem rede, não consultei o remoto)"; com rede: "já existe no remoto" |

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Arquivo de outro processo no destino fica, saída 1 | CT-09, ensaio real | antes do clone local e depois da falha da rede | passou |
| Sem rede com o destino trocado: nada apagado nem escrito fora, saída 1 | CT-10, ensaio real | link para pasta vazia, com conteúdo, outro repositório, alvo ausente; pasta trocada; pasta de cima trocada | passou, 42 de 42 |
| Sem rede, a mensagem não afirma que a branch existe no remoto | CT-11, ensaio real | branch já presente na base | passou |
| Com rede, nada mudou | CT-12, ensaio real e `Nasce.test_com_a_rede_o_clone_e_o_de_hoje` | sem a frase "sem rede" | passou |
| Módulos que o delta toca | CT-13, `unittest` | n/a | passou |
| Mutação | CT-14, jobs do CI no head | condições mudadas com mutante declarado | passou |

Acessibilidade e permissões de usuário: n/a (ferramenta de linha de comando).

## Como foi ensaiado
O `bin/forge-copia` do head, com o git e a base de objetos reais da máquina, só em pasta descartável do scratchpad. Sem rede: proxies do processo numa porta fechada. Cada troca entra por um invólucro, logo antes ou logo depois do comando da vez (clone pela rede, clone local, gravação do origin, `switch`). O alvo de fora é comparado por conteúdo, modo e data de cada entrada: igual em todos os casos. Nas trocas a partir do clone local, a saída diz que o destino mudou e que nada dele foi apagado; o que o comando criou fica na pasta renomeada. Os 42 casos são os feitos até a última conferência do destino; duas trocas depois dela saíram com 0, sem nada escrito nem apagado fora, como o limite que a volta declarou.

## Sondas
- S7 · sem rede, arquivo alheio antes do clone local · espera: rc 1 e o arquivo fica · obtido: rc 1, arquivo intacto, "fica, com o que há nela"
- S8 · sem rede, destino vira link para outro repositório antes do switch · espera: rc 1, fora intacto · obtido: rc 1, fora intacto, "mudou de lugar no meio da criação"
- S9 · sem rede, pasta de cima do destino vira link · espera: rc 1, fora intacto · obtido: rc 1, fora intacto
- S10 · com rede, branch já no remoto · espera: rc 0 e a mensagem de antes · obtido: rc 0, "já existe no remoto", sem "sem rede"

## Execução
- `python3 -m unittest tests.test_forge_copia_local tests.test_testes_tocados`: `Ran 296 tests in 737.708s`, `OK (skipped=1)`. O pulado é `MedidaDaVagaPesada.test_conta_a_pesada_viva_sem_gravar_a_linha_de_comando_dela` (`/proc` do sandbox), fora do delta e não contado como aprovado aqui.
- `bin/forge-mutante --cobertura --base aafe24463cf1cbf709e2c2bc8fccab8087c896c6`: rc 0. Com `--base 1caafe32e…` (head reprovado, não aprovado) dá rc 1 só por duas condições `apagada`, trocadas por outras que têm mutante. Mutação local não rodada, por ordem do brief.
- Specs antigas do delta conferidas: o trecho acompanha o código (`real` para `onde`), sem teste retirado.
- Rodado como root: recusa por permissão de arquivo não se prova aqui.
- Janela de carga, pelo `cpu.stat` do cgroup (sem `cpu.pressure`), numa repetição de 7 casos do ensaio, todos com o resultado esperado: início `usage_usec 48325051437`, `throttled_usec 40500378009`; fim `usage_usec 48415800316`, `throttled_usec 40559829016` (23 s, com estrangulamento). Nenhuma medida de tempo entrou no veredito.
- `bin/forge-testes --vermelho 1caafe32e6cf438d841f2cdd9249d77163ae525b --modulos test_forge_copia_local` (rc 0; abaixo, o cabeçalho, as provas e a contagem):

```
vermelho: base=1caafe32e6cf head=4a036fde7ed1 módulos=test_forge_copia_local (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-sem-rede-l1.md
Conferencia.test_destino_que_vira_link_antes_dos_hooks_nao_liga_os_de_fora · H=ok · B=falha · prova (asserção)
Conferencia.test_destino_que_vira_link_no_meio_nao_escreve_fora · H=ok · B=falha · prova (asserção)
Conferencia.test_destino_que_vira_link_para_pasta_vazia_nao_recebe_o_clone · H=ok · B=falha · prova (asserção)
Nasce.test_sem_rede_a_branch_que_ja_existe_e_dita_da_base_nao_do_remoto · H=ok · B=falha · prova (asserção)
Recusa.test_arquivo_alheio_que_entra_antes_do_clone_local_fica · H=ok · B=erro · prova (exceção)
Recusa.test_clone_local_que_falha_nao_deixa_pasta · H=ok · B=falha · prova (asserção)
Recusa.test_destino_que_ja_era_link_vale_com_a_rede_e_nao_sem_ela · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=19; prova (asserção)=6; prova (exceção)=1
```

## Rodada anterior (E900.1742): reprovado em `1caafe32e6cf438d841f2cdd9249d77163ae525b`

Reprovado: uma recusa apaga arquivo que não é da cópia, e o CI do head tem dois testes vermelhos. O caminho principal, sem rede e com rede, funciona.

### CI daquele head
`gh pr checks 2090` no commit testado: vermelhos `suíte (python 3.12, parte 2/10)`, `suíte (python 3.12, parte 8/10)` e `bateria`; `parecer-review` e `parecer-seguranca` reprovados. Os dois testes vermelhos já estão com o autor e não foram reinvestigados aqui. Os dois jobs `mutação (specs do diff)` passaram. Sem linha de CI verde neste parecer.

### Achados daquela rodada
- A1 (bloqueante) bin/forge-copia:3409 · reproduzido: arquivo posto na pasta entre a conferência de vazia e o clone local é apagado na recusa (rc 1, "apaguei a cópia"); o pedido é não apagar o que já estava lá. O mesmo do review.
- A2 (bloqueante) tests/test_testes_tocados.py:97 · CI vermelho (parte 2/10): test_caminhos_conhecidos_rodam_so_os_modulos_do_mapa não tem test_forge_copia_local na lista esperada do bin/forge-copia.
- A3 (bloqueante) tests/test_forge_copia.py:132 · CI vermelho (parte 8/10): test_clone_que_falha_sai_1_antes_de_procurar_a_base não aceita "não criei" na saída, que agora aparece na recusa sem rede.
- A4 (recomendado) bin/forge-copia:536 · sem rede, a saída diz "a branch já existe no remoto; parto do head dela", mas a ref lida é a da base de objetos. O mesmo do review.

### Plano e critério → teste → resultado
Critérios tirados da etapa E900.1742; desenho em `docs/arquitetura/copia-sem-rede.md`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: sem rede, a cópia nasce, aceita commit e mostra o origin do GitHub | CT-01, ensaio real | rede cortada só no processo | passou |
| CA-1: com rede, o caminho de sempre | CT-02, ensaio real e `Nasce.test_com_a_rede_o_clone_e_o_de_hoje` | nenhum clone local | passou |
| CA-2: `--revisao` e `--d2` saem 1 | CT-03, ensaio real e `Recusa.test_revisao_e_d2_saem_1_sem_pasta` | pasta vazia que já existia fica | passou |
| CA-2: sem base e base alterada saem 1 | CT-04, ensaio real (sem base), módulo e sondas S2 a S5 | sem marca, alternates, sem objetos, sem develop, link | passou |
| CA-2: destino ocupado não é apagado nem alterado | CT-05, `Recusa.test_destino_ocupado_ou_trocado_depois_da_falha_fica_como_esta`, sondas S1 e S6 | ocupado antes, depois da falha da rede e antes do clone local | falhou na S1 (A1) |
| CA-3: os 20 casos do módulo verdes | CT-06, `python3 -m unittest tests.test_forge_copia_local` | n/a | passou, 20 de 20 |
| CA-3: mutação pelo CI do head | CT-07, jobs `mutação (specs do diff)` | condições mudadas com mutante declarado | passou |
| CA-4: as duas diferenças do autor | CT-08, análise abaixo | origin fora do GitHub, pasta reusada | respeitam o desenho, a segunda depende do A1 |

Acessibilidade e permissões de usuário: n/a (ferramenta de linha de comando). Falha de rede, entradas inválidas e limites estão nas linhas acima.

### Cenários e resultado real
- CT-01: `bin/forge-copia` da branch, com a base de objetos da máquina e os proxies HTTPS do processo apontando para uma porta fechada. O clone pela rede falhou e a cópia nasceu em aafe24463cf1 (origin/develop), com a linha "sem rede: da base de objetos, atualizada em 2027-01-01 22:55 UTC". O alternates tem uma linha, a da base. Um commit vazio entrou sobre esse head, e `git remote -v` mostra `https://github.com/rodrigo-isensee/Forge` para fetch e push.
- CT-02: o mesmo comando sem o corte: sem a frase "sem rede", mesmo head e config local igual à da cópia sem rede.
- CT-03 e CT-04, reais: as três recusas (`--revisao`, `--d2`, origin sem base) saíram com 1, disseram o motivo e não deixaram pasta.
- Destino já ocupado antes do comando sai com 2, pela recusa geral que este diff não muda; a pasta fica como está. Depois da falha da rede, sai com 1.

### Sondas daquela rodada
- S1 · arquivo alheio na pasta, posto antes do clone local · espera: rc 1 e o arquivo fica · obtido: rc 1, pasta e arquivo apagados
- S2 · base com alternates · espera: rc 1, motivo, sem pasta · obtido: rc 1, "depende de outra pasta de objetos", sem pasta
- S3 · base sem forge.conferida · espera: rc 1, motivo, sem pasta · obtido: rc 1, "não tem forge.conferida", sem pasta
- S4 · base sem os objetos · espera: rc 1 e sem pasta · obtido: rc 1, "o clone da base falhou (rc 128)", sem pasta
- S5 · base sem a ref develop · espera: rc 1 e sem pasta · obtido: rc 1, "nenhuma destas refs existe no clone", sem pasta
- S6 · destino com arquivo antes do comando · espera: recusa e arquivo intacto · obtido: rc 2, "já existe e não está vazio", arquivo intacto

### As duas diferenças apontadas pelo autor
- **Origin fora do GitHub, sem rede, sai com 1:** respeita o desenho, que não precisa mudar. As refs dessa base vêm do repositório principal, e o desenho proíbe o principal como fonte.
- **Pasta criada e travada pelo comando, reusada se ainda vazia:** respeita a intenção (não apagar nem usar o que é de outro), desde que o A1 seja corrigido. O texto do desenho (`lexists(real)` sai 1) precisa descrever o reuso; é do `software-architect`. A trava só vale para quem a pede, então o corpo do PR não deve afirmar que não há intervalo.

### Para a volta
A1: quando o próprio clone local falha, desfazer como no clone pela rede (`desfazer(git_falhou=True)`), com um teste de arquivo alheio e o mutante do ramo. Hoje `Recusa.test_clone_local_que_falha_nao_deixa_pasta` só cobre a pasta sem nada alheio.

### Execução daquela rodada
- `python3 -m unittest tests.test_forge_copia_local`: `Ran 20 tests in 34.798s`, `OK`.
- `bin/forge-mutante --cobertura --base aafe24463cf1cbf709e2c2bc8fccab8087c896c6`: rc 0, todas as linhas listadas como `coberta` (declarado; a prova é a do CI). Mutação local não rodada, por ordem do brief.
- Rodado como root: recusa por permissão de arquivo não se prova aqui. Carga da máquina pelo `uptime`, de 9,57 a 24,10 (1 min); nenhuma medida de tempo foi usada no veredito.
- `bin/forge-testes --vermelho aafe24463cf1cbf709e2c2bc8fccab8087c896c6 --modulos test_forge_copia_local`:

```
vermelho: base=aafe24463cf1 head=1caafe32e6cf módulos=test_forge_copia_local (restrito por --modulos)
revertidos à base: bin/forge-copia, bin/forge-testes, changelog.d/v052-copia-sem-rede-l1.md
mantidos no HEAD: tests/mutantes/v052-copia-sem-rede-l1-2.json, tests/mutantes/v052-copia-sem-rede-l1.json, tests/test_forge_copia_local.py
contagem: não prova (passa na base)=1; prova (asserção)=19
```

O que não prova é `Nasce.test_com_a_rede_o_clone_e_o_de_hoje`, guarda do comportamento que não muda.
