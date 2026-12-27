---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-religa-espera
commit: d8848427f9af5e009a4b6269f16b0a918468edbe
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-27
---
# QA: v049, o `--instalar` volta a criar a espera (PR 1831, COPIA-LEVE-DISCO K3, E1.4074)

- ci: d8848427f9af5e009a4b6269f16b0a918468edbe verde

Fora da linha acima: `catraca` e `catraca (conferência)` reprovam por três testes existentes mudados e esperam o rótulo `afrouxa-regra` do dono; `bateria (espera parecer)` espera este parecer.

## Achados
- A1 (recomendado) bin/forge-copia:630 · `.gitignore` vazio em deps-espera ou deps (rodada morta entre criar e escrever) desliga o reaproveitamento até alguém apagá-lo à mão: a cópia só avisa e o deps --selar sai 1. Reproduzido.

## Medida no brinquedo
Projeto npm com lockfile, um pacote de 40 MB aleatórios e um pequeno, registro local, XFS, pasta descartável (apagada no fim). Ferramenta extraída por `git archive` da base `cf726a3` (develop) e do `commit:`. MB = 10^6 bytes; "próprio" = extensões sem a marca `shared` no `filefrag -v`.

| `node_modules` | develop, próprio | Revisar-sha, próprio | Revisar-sha, compartilhado |
|---|---|---|---|
| 1ª cópia, sozinha | 40,02 MB | 0,00 MB (divide com a espera) | 40,02 MB |
| 2ª cópia, depois da promoção | 40,02 MB | 0,00 MB | 40,02 MB |
| 1ª cópia, depois da 2ª | 40,02 MB | 0,00 MB | 40,02 MB |

| Cópia inteira e tempo | develop | Revisar-sha |
|---|---|---|
| 2ª cópia, total próprio | 40,21 MB | **0,20 MB** (meta: 50 MB) |
| criar a 1ª (duas rodadas) | 3,23 s · 0,71 s | 1,66 s · 0,88 s |
| criar a 2ª (duas rodadas) | 2,35 s · 0,79 s | 0,37 s · 0,17 s |

- O `du -sm` da 2ª cópia segue em 39 MB, porque conta o bloco compartilhado.
- A meta vale para o brinquedo. Projeto cuja árvore versionada passa de 50 MB não cabe só com este corte (arquitetura, seção 5); não medido aqui.
- A 2ª cópia criada **antes** da promoção instala a própria (40,02 MB) e avisa "já há uma espera completa da chave". O ganho começa depois do `deps --selar`.
- Janela de carga: `cpu.pressure` não existe no cgroup; `cpu.stat` `usage_usec` foi de 188442076992 a 188483204391 na segunda rodada. Os tempos são informativos, não critério.
- Promoção: o `deps --selar` recusa dentro do sandbox. A medida chamou `travar` e `selar_esperas` da ferramenta na pasta do brinquedo. O caminho pelo atalho, fora do sandbox, não foi testado.

## A segunda cópia funciona
- `npm run ola` roda nas duas e imprime o mesmo.
- Reescrevi `pequeno/index.js` e 4 KB do pacote grande na 2ª cópia, sem trocar o inode. A 1ª continuou imprimindo a versão original; os hashes dos dois arquivos na 1ª e no modelo seguiram iguais entre si e diferentes dos da 2ª.
- `git status -uall` vazio nas duas cópias. No principal só aparecem as próprias cópias em `.forge/wt/` (o brinquedo não as ignora, igual na develop). Nada de `.forge/deps*`, nem com o `info/exclude` esvaziado.

## Mensagens quando não dá para reaproveitar
| Caso | Saída | rc |
|---|---|---|
| lockfile diferente | `aviso: sem modelo de dependências da chave <chave> (falta o modelo ou a âncora); instalo a própria`, instala e cria espera da chave nova | 0 |
| sem lockfile | `nenhuma stack detectada na cópia (sem lockfile, ...); nada a instalar` | 0 |
| pnpm, sem o programa | o aviso de sem modelo e `comando de instalação indisponível (pnpm)` | 1 |
| pnpm (programa falso) | o aviso de sem modelo, instala, sem espera e sem aviso de espera | 0 |
| yarn (`yarn.lock`) | a mesma de sem lockfile | 0 |

A do yarn diz "sem lockfile" havendo um `yarn.lock`; o texto é anterior a este PR e não muda nele.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.4074 MB e tempo | CT-01 medida no brinquedo | 1ª e 2ª cópia, base e head | passou |
| E1.4074 cópia funciona | CT-02 script, mudança numa cópia, git do projeto | escrita no lugar | passou |
| E1.4074 sem reaproveitar | CT-03 a CT-06 lockfile diferente, sem lockfile, pnpm, yarn | sem arquivo, sem programa | passou |
| K3 fora do git | `test_a3_4_sem_o_gitignore_nao_ha_espera` e CT-02 | `.gitignore` ausente ou alheio | passou |
| K3 a chave não trava | `test_a3_2_modelo_com_ancora_fica_e_so_a_sobra_sai` e os de morte no meio | rodada interrompida | passou |
| K3 quando a espera nasce | `test_a3_3_so_o_par_modelo_e_ancora_barra_a_espera`, `test_a3_5_lockfile_que_nunca_promove_nao_cria_espera` e CT-05 | só modelo ou só âncora | passou |
| borda | CT-07 `.gitignore` vazio | escrita interrompida | falhou (A1, baixo) |

## Testes, vermelho e mutação
- `python3 -m unittest tests.test_forge_copia_deps` no `commit:`: `Ran 164 tests in 121.682s`, `OK`.
- `bin/forge-testes --vermelho cf726a3ff89f93235e9f81fbf13fee608e286fae --modulos test_forge_copia_deps`, rc=0:

```
vermelho: base=cf726a3ff89f head=d8848427f9af módulos=test_forge_copia_deps (restrito por --modulos)
contagem: não prova (passa na base)=39; prova (API ausente)=1; prova (asserção)=6; prova (exceção)=118
```

As seis provas por asserção são testes de `Modelo` (par modelo e âncora, `.gitignore`, falha que só avisa, disco e chave com modelo, escrita sem sobra, uma espera por chave).

- Mutação: não rodada à mão (máquina carregada, por decisão do brief). Jobs `mutação (specs do diff)` do PR, todos verdes, contados no log: `religa-espera` 8, `-2` 8, `-3` 8, `espera` 7, `selar-diz-certo` 7, `espera-desligada` 2 mortos; nenhum sobrevivente nem "sem veredito".
- `bin/forge-mutante --cobertura --base cf726a3ff89f93235e9f81fbf13fee608e286fae`: as linhas de guarda listadas saem `coberta`.

## Testes existentes com valor trocado
Conferi `test_novo_preso_*`: a versão nova exige o que o corte promete (a sobra sai, o `--seco` diz o mesmo e nada escreve) no lugar da recusa permanente, que era o defeito. A catraca aponta ainda `test_p2_8_morte_depois_da_ancora_nova` e `test_destino_que_e_link_nao_e_seguido`; a troca está descrita no corpo do PR. O rótulo é decisão do dono.

## Não verificado
- Promoção em projeto real pelo atalho, fora do sandbox.
- Duas cópias criando `deps-espera` no mesmo instante.
- Suíte inteira (só no CI).
