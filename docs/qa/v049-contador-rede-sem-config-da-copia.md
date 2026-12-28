---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-contador-rede-sem-config-da-copia
commit: f1ccc11269bc64be1acaa6f968f2fa27e8aaf6c4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-28
---
# QA: v049, contador lê o servidor sem a config da cópia (PR 1891, E1.4209)

Aprovado. O contador dá o mesmo número de antes na leitura normal e não roda, na leitura do servidor, o programa nem a credencial definidos só na config da cópia. Restam dois achados baixos sobre a mensagem de erro.

- ci: f1ccc11269bc64be1acaa6f968f2fa27e8aaf6c4 verde
- afrouxamento real: não. A mudança só restringe (programa, credencial, gancho e protocolo vindos da cópia deixam de valer) e troca uma versão estimada pela marca por erro. Nos testes já existentes mudou o git falso, não o que se afirma; as duas specs antigas seguem a mesma guarda no trecho novo. O rótulo de afrouxamento não se aplica.

## Achados

- A1 (recomendado) bin/forge-contador:51 · config do git ilegível ou `--raiz` inexistente: o erro diz só que não leu a config, sem próximo passo; com `--ref`, a base mostrava o arquivo e a linha quebrada, e agora isso se perde.
- A2 (recomendado) bin/forge-contador:139 · cópia parcial com `--ref` e busca negada por ssh só da cópia ou origin fora do ar: o erro sugere tirar o uploadpack e não cita a chave trocada; o erro do git e a saída pela cópia completa aparecem.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.4209: número certo com config trocada | CT-02, CT-03; `ConfigDaCopia` T1 a T7 | config direta, incluída, de worktree e worktree ligada | passou |
| E1.4209: erro claro com o próximo passo | CT-04, CT-05 | config ilegível, protocolo recusado, cópia parcial | passou, com A1 e A2 |
| E1.4209: leitura normal igual à de antes | CT-01; `ConfigDaCopia` L1 a L4 | com e sem `--ref` | passou |
| E1.4209: nenhum controle mais fraco | CT-07; linha `afrouxamento real` | n/a | passou |
| R-QA: teste novo vermelho antes do verde | CT-06 | n/a | passou |

## Cenários e resultado real

Base `28756934c2ee1297a40d05eae43ea6ee6d75dcc9` e head lado a lado, git 2.53.0. Os cenários próprios usam repositórios descartáveis e um programa de teste que só grava um marcador.

- CT-01, cópia do Forge: sem opção, `--ref origin/develop`, `--ref HEAD`, `--por-dia` (com e sem `--ref`), `--inicio` e `--quadro`: stdout e código iguais entre base e head (`0.51.0: 6 de 20` sem `--ref`). Atalho por link simbólico com `python3 -I`: conta.
- CT-02, `uploadpack` na config da cópia (direto, por `include.path`, por worktree e em worktree ligada) e `core.fsmonitor`: a base roda o programa; o head não roda e dá o mesmo número, com e sem `--ref`.
- CT-03, `remote.origin.vcs` e gancho de proxy do protocolo git: a base roda o programa; o head recusa o transporte (código 2, com `conte por uma ref local com --ref`). Com `--ref`, o número certo.
- CT-04, ssh definido só na cópia (sem a variável de ambiente de ssh): o head sai com código 2, cita `core.sshcommand` e diz onde gravar; gravada a chave na config do usuário, conta. Ajudante de credencial por URL na cópia: não roda e o erro cita a chave. Política de protocolo do usuário que proíbe o origin: base e head recusam.
- CT-05, cópia parcial com `uploadpack` na cópia: código 2; tirada a chave, como o erro manda, conta. Com o origin fora do ar e `--ref`: a base estimava `0.0.1` pela falta do arquivo; o head sai com erro.
- CT-06, vermelho antes do verde (`bin/forge-testes --vermelho`, só o módulo do contador):

```
vermelho: base=28756934c2ee head=f1ccc11269bc módulos=test_forge_contador (restrito por --modulos)
revertidos à base: bin/forge-contador, changelog.d/v049-contador-rede-sem-config-da-copia.md
tests.test_forge_contador.ConfigDaCopia.test_busca_da_copia_parcial_nao_roda_a_manutencao_da_copia · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.ConfigDaCopia.test_conferir_se_o_commit_existe_nao_busca_na_rede · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.ConfigDaCopia.test_config_ilegivel_e_erro_claro · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.ConfigDaCopia.test_copia_parcial_busca_pelo_ssh_do_usuario · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.ConfigDaCopia.test_copia_parcial_nao_busca_pelo_programa_da_copia · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.ConfigDaCopia.test_l1_ssh_da_config_do_usuario_roda · H=ok · B=ok · não prova (passa na base)
tests.test_forge_contador.ConfigDaCopia.test_l2_https_com_a_credencial_e_o_certificado_do_usuario · H=ok · B=ok · não prova (passa na base)
tests.test_forge_contador.ConfigDaCopia.test_l3_apelido_de_url_do_usuario · H=ok · B=ok · não prova (passa na base)
tests.test_forge_contador.ConfigDaCopia.test_l4_copia_parcial_le_a_versao_do_plugin_json · H=ok · B=ok · não prova (passa na base)
tests.test_forge_contador.ConfigDaCopia.test_leitura_do_log_nao_roda_o_gpg_da_copia · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.ConfigDaCopia.test_restricao_do_ambiente_de_quem_chama_segue_valendo · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.ConfigDaCopia.test_t1_uploadpack_da_copia_nao_roda · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.ConfigDaCopia.test_t2_busca_do_commit_que_falta_nao_roda · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.ConfigDaCopia.test_t3_ssh_da_copia_nao_roda · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.ConfigDaCopia.test_t4_desvio_para_programa_nao_roda · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.ConfigDaCopia.test_t5_credencial_da_copia_nao_roda_nem_recebe_a_senha · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.ConfigDaCopia.test_t6_askpass_da_copia_nao_roda · H=ok · B=falha · prova (asserção)
tests.test_forge_contador.ConfigDaCopia.test_t7_gancho_da_copia_nao_roda · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=78; prova (asserção)=14
```

- CT-07, `python3 -m unittest tests.test_forge_contador`: `Ran 92 tests`, `OK`.

## Mutação (a do CI, run do head)

Os jobs rodam no commit de merge do PR, cujos pais são a base e o head acima (`base=28756934c2ee1297a40d05eae43ea6ee6d75dcc9`, `rev=ce3fee600c04b70f9ab0cf120392d707344edcbe`). Todos os mutantes morreram:

| Spec | Morreram |
|---|---|
| `tests/mutantes/v049-contador-rede.json` | 8 de 8 |
| `tests/mutantes/v049-contador-rede-2.json` | 8 de 8 |
| `tests/mutantes/v048-contador-develop-atual-2.json` | 6 de 6 |
| `tests/mutantes/v0480-contador-versao.json` | 8 de 8 |

`bin/forge-mutante --cobertura --base <base>`: cada condição mudada em `bin/forge-contador` saiu `coberta`, nenhuma sem mutante.

## Não verificado

Servidor ssh ou https real, leitura atrás de proxy e outras versões do git. A suíte inteira é a do CI.
