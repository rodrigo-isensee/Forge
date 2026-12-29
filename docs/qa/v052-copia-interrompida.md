---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-interrompida
commit: 2b655b2896cd7a2e562384510a68bd018bdc1ca3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-28
---
# QA: v052 E900.575, remoção de cópia interrompida (PR 1921)

Aprovado. Nos ensaios, a remoção interrompida não perdeu arquivo, commit nem stash, e a cópia limpa e enviada continuou saindo na mesma passada. Sobra um achado baixo, sem perda de dados.

afrouxamento real: não. Toda sobra que antes saía sem conferir passa a ser conferida, o limpar da worktree ganhou uma segunda conferência e nenhuma trava saiu. Única diferença de sinal: o que não é pasta no `.lixo/` sem a marca deixa de contar como falha (rc 0, só listado), e nada dele é apagado.

- ci: 2b655b2896cd7a2e562384510a68bd018bdc1ca3 verde

`gh api .../commits/2b655b2896cd/check-runs`: suíte 1/10 a 10/10, `mutação (specs do diff)` das quatro specs (`v052-copia-interrompida.json`, `v052-copia-interrompida-2.json`, `v0479-limpeza-fim-item.json`, `v049-copia-varrer-apagar-3.json`), catraca e instalação com `success`. A saída da mutação não está colada: o registro do job fica em destino de rede não liberado. A mutação não rodou à mão (brief).

## Achados
- A1 (recomendado) bin/forge-copia:2120 · worktree limpa interrompida não sai mais se o nome foi recriado (volta como `<nome>-<época>`) ou se houve `git worktree prune` antes da passada: a administração não casa e ela fica até ser tirada à mão. Nada se perde.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 interrupção não apaga trabalho não enviado | CT-01 a CT-05 e `tests/test_forge_copia_interrompida.py` | arquivo, commit, stash; clone, worktree, limpar, `--entregues` | passou |
| CA-2 cópia limpa e enviada sai na mesma passada | CT-06, CT-07 | interrompida, erro de escrita, `--entregues` | passou |
| CA-3 nada se acumula em duas passadas | CT-08 a CT-11 | nome repetido, nome tomado, sobra antiga | passou com a ressalva do A1 |
| CA-4 o que já saía conferido continua saindo | `tests/test_forge_copia_varrer.py` | `n/a` | passou |

## Plano
Correção sem especificação nova: os critérios vêm do objetivo do pedido. Todas as cópias são fictícias, em pasta temporária; `gh` e `origin` são falsos. Permissões e acessibilidade: `n/a` (ferramenta de linha de comando).

## Cenários e resultado real
Ensaios do QA com roteiro próprio (fora do repositório): o processo para logo depois da troca de nome, o arquivo é escrito pelo caminho do `.lixo/` e o sinal vem de fora.

| Cenário | O que foi feito | Resultado |
|---|---|---|
| CT-01 | SIGTERM, SIGKILL, SIGHUP e SIGINT com escrita, em clone, worktree pelo varrer e worktree pelo limpar (12 casos), duas passadas | a cópia volta ao nome, o arquivo fica e o `.lixo/` fica vazio |
| CT-02 | commit não enviado e stash no clone, SIGKILL, cópia envelhecida para o uso recente não ser o motivo | fica por `commit fora da origem` e por `stash` |
| CT-03 | `limpar` pausado na janela e `varrer --apagar` concorrente (o limpar não toma a trava) | nada se perde; o limpar sai com rc 1 e `No such file or directory` |
| CT-04 | `--entregues` interrompido, com escrita | fica: `tem mudança ou arquivo novo` |
| CT-05 | `git worktree prune --expire=now` entre a parada e a passada | arquivo preservado; a cópia fica (ver A1) |
| CT-06 | limpa interrompida: clone, worktree, limpar e `--entregues` | volta e é apagada na mesma passada; a segunda passada não lista nada |
| CT-07 | escrita no kernel falhando logo depois da troca de nome (`RLIMIT_FSIZE=0`, erro 27) e erro de falta de espaço simulado na troca que dá a marca | a sobra fica; a passada seguinte apaga a limpa e segura a suja |
| CT-08 | duas paradas seguidas na mesma cópia | o nome não ganha época acumulada |
| CT-09 | nome recriado, cópia limpa | o clone sai na mesma passada; a worktree fica (A1) |
| CT-10 | sobra no formato anterior, completa e limpa | volta e sai |
| CT-11 | sobra no formato anterior, sem o `.git/HEAD` | volta e fica listada |

Disco cheio de verdade (sistema de arquivos sem espaço) não foi ensaiado: o CT-07 usa falha de escrita por limite de tamanho e erro injetado.

## Execução
- `python3 -m unittest tests.test_forge_copia_interrompida tests.test_forge_copia_varrer`: `Ran 147 tests in 494.405s`, `OK` (carga da máquina acima de 20).
- Roteiro do QA: 11 cenários; na primeira rodada um falhou por erro do próprio ensaio (a sobra "incompleta" não tinha perdido nada) e, corrigidos ele e o envelhecimento do CT-02, os dois passaram.
- `bin/forge-mutante --cobertura --base e1f7809d9d24a7a6d1479ca8fee28b936e2d2735`: as condições Python mudadas em `bin/forge-copia` (linhas 1565, 1749, 1751, 1782, 2147 e 2149) saem `coberta`.

## Vermelho antes do verde
O caso que passa na base guarda o que já valia (o commit feito na janela segue na branch).

```
vermelho: base=e1f7809d9d24 head=2b655b2896cd módulos=test_forge_copia_interrompida (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-interrompida.md
mantidos no HEAD: tests/mutantes/v0479-limpeza-fim-item.json, tests/mutantes/v049-copia-varrer-apagar-3.json, tests/mutantes/v052-copia-interrompida-2.json, tests/mutantes/v052-copia-interrompida.json, tests/test_forge_copia_em_uso.py, tests/test_forge_copia_interrompida.py, tests/test_forge_copia_varrer.py, tests/test_testes_tocados.py
tests.test_forge_copia_interrompida.Interrompida.test_limpar_com_commit_feito_na_janela_sai_e_o_commit_segue_na_branch · H=ok · B=ok · não prova (passa na base)
tests.test_forge_copia_interrompida.Interrompida.test_limpar_reconfere_a_worktree_depois_da_troca_de_nome · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_interrompida.Interrompida.test_sobra_que_nao_volta_a_nome_nenhum_espera_e_conta_como_falha · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_interrompida.Interrompida.test_t1_sinal_na_janela_com_escrita_volta_ao_nome · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_interrompida.Interrompida.test_t3_disco_cheio_na_reconferencia_volta_ao_nome · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_interrompida.Interrompida.test_t4_limpar_da_worktree_interrompido_volta_ao_nome · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_interrompida.Interrompida.test_t5_nome_e_nome_com_a_epoca_recriados_vira_fica · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_interrompida.Interrompida.test_t5_nome_recriado_volta_com_a_epoca · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_interrompida.Interrompida.test_t6_sinal_na_janela_sem_escrita_e_conferida_e_apagada_na_mesma_passada · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_interrompida.Interrompida.test_t7_sinal_no_meio_da_remocao_a_seguinte_termina · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_interrompida.Interrompida.test_t8_o_que_nao_e_pasta_fica_no_lixo_e_nada_e_sobrescrito · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_interrompida.InterrompidaEntregue.test_t2_sinal_na_janela_com_escrita_volta_ao_nome · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=11
```
