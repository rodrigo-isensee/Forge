---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-espera-vencida
commit: 9f40ad6664c98d947d9651cfba55b615ab5c87b7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, `deps --selar` apaga a espera vencida (E1.3494, E1.3508, PR 1685)

Afrouxamento real: não. O diff não tira regra, hook, catraca nem teste; só acrescenta testes, e o mutante antigo cujo trecho mudou segue na mesma guarda. O que muda é o produto: a espera que antes ficava para sempre agora sai depois do prazo, como manda a P4.1 (`desenho-copia-estado-por-projeto-2212.md`, §5).

Aprovado, sem achado. Escopo: o diff `7fbde4b0..9f40ad66`.

- ci: 9f40ad6664c98d947d9651cfba55b615ab5c87b7 verde

## Critério → teste → resultado
Critérios tirados da P4.1 e do E1.3494.

| Critério | Teste (`EsperaVencida`, salvo indicação) | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 sem `registro.json` sai com mais de 1 h de vista | `test_sem_registro_sai_com_mais_de_1_h_de_vista`; à mão | 1 h menos 5 min e mais 1 min | passou |
| CA-2 só modelo, só âncora e erro de sistema saem com mais de 7 dias | `test_so_modelo_so_ancora_e_erro_de_sistema_saem_com_mais_de_7_dias`, `test_vigente_sem_declaracao_sai_com_mais_de_7_dias`; à mão | 7 dias menos 5 min e mais 1 min, `.novo` presa | passou |
| CA-3 nome fora do padrão fica sempre, sem vista | `test_nome_fora_do_padrao_fica_sempre_e_sem_vista`; à mão | 30 dias (teste), nome em maiúsculas (à mão) | passou |
| CA-4 a idade é a da vista, nunca a do mtime da espera, e não se renova | `test_touch_na_espera_nao_muda_a_idade`; à mão | mtime antigo e novo | passou |
| CA-5 link, arquivo e FIFO saem por `unlink`, sem tocar o alvo | `test_espera_que_e_link_arquivo_ou_fifo_sai_por_unlink` | 7 dias, pasta marcador | passou (CI) |
| CA-6 a vista que não abre, não grava ou não sai não pendura nem para a rodada | `test_vista_que_nao_e_arquivo_comum_nao_e_seguida_nem_pendura`, `test_vista_que_nao_grava_ou_nao_sai_nao_para_a_rodada`, `test_vencida_que_nao_sai_guarda_a_vista` | link, link quebrado, FIFO, pasta, disco cheio | passou (CI) |
| CA-7 `--seco` não cria vista nem apaga, e diz o que apagaria | `test_seco_nao_cria_vista_nem_apaga`, `test_seco_que_promoveria_nao_tira_a_vista`; à mão | sem a pasta das âncoras | passou |
| CA-8 a vista sai com a espera promovida ou apagada | `test_a_vista_sai_com_a_promovida_a_recusada_e_a_repetida`; à mão | vista de 8 dias em espera íntegra | passou |
| CA-9 rodada de um projeto não toca vista nem espera de outro | `PorProjeto.test_rodada_num_projeto_nao_toca_a_vista_nem_a_espera_vencida_do_outro` | duas casas, mesmo nome | passou (CI) |

## Cenários à mão, head contra base
Fixação de `tests/test_forge_copia_deps.py`, com `HOME` e `XDG_STATE_HOME` temporários; o estado real não foi tocado. O `bin/` da base saiu de `git archive 7fbde4b0`. Cada caso nasceu novo, com o mtime da espera em 1970, sem vista e com a vista envelhecida por `utime` para 55 min, 61 min, 7 dias menos 5 min e 7 dias mais 1 min. Cada um rodou `--seco` e depois a rodada real.

| Caso | Base | Head |
|---|---|---|
| sem `registro.json` | fica em todas as idades, sem linha | fica sem vista e com 55 min; a partir de 61 min o `--seco` diz `apagaria` e a rodada apaga a espera e a vista |
| com `registro.json`, só o modelo | fica em todas | fica até 7 dias menos 5 min; com 7 dias mais 1 min, `apagada`; o modelo fica |
| com `registro.json`, só a âncora | fica em todas | o mesmo |
| `.manifesto.novo` presa (erro de sistema) | fica em todas | o mesmo |
| nome fora do padrão | fica em todas | fica em todas; não cria vista |
| espera íntegra | promovida; a vista posta à mão sobra | promovida em todas as idades; a vista sai |

O `--seco` saiu 0 e não escreveu nada em nenhum dos casos, nos dois lados.

## Vermelho antes do verde
`forge-testes --vermelho 7fbde4b07689bd6fb75560d550a5ac5354044c16 --modulos test_forge_copia_deps` (o do plugin), saída 0, nenhum teste cai no HEAD:

```
vermelho: base=7fbde4b07689 head=9f40ad6664c9 módulos=test_forge_copia_deps (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-selar-espera-vencida.md
EsperaVencida.test_a_vista_sai_com_a_promovida_a_recusada_e_a_repetida · H=ok · B=falha · prova (asserção)
EsperaVencida.test_espera_que_e_link_arquivo_ou_fifo_sai_por_unlink · H=ok · B=falha · prova (asserção)
EsperaVencida.test_seco_nao_cria_vista_nem_apaga · H=ok · B=erro · prova (exceção)
EsperaVencida.test_sem_registro_sai_com_mais_de_1_h_de_vista · H=ok · B=erro · prova (exceção)
EsperaVencida.test_so_modelo_so_ancora_e_erro_de_sistema_saem_com_mais_de_7_dias · H=ok · B=falha · prova (asserção)
EsperaVencida.test_touch_na_espera_nao_muda_a_idade · H=ok · B=erro · prova (exceção)
EsperaVencida.test_vencida_que_nao_sai_guarda_a_vista · H=ok · B=erro · prova (exceção)
EsperaVencida.test_vigente_sem_declaracao_sai_com_mais_de_7_dias · H=ok · B=falha · prova (asserção)
EsperaVencida.test_vista_que_nao_e_arquivo_comum_nao_e_seguida_nem_pendura · H=ok · B=erro · prova (exceção)
EsperaVencida.test_vista_que_nao_grava_ou_nao_sai_nao_para_a_rodada · H=ok · B=erro · prova (exceção)
PorProjeto.test_rodada_num_projeto_nao_toca_a_vista_nem_a_espera_vencida_do_outro · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=124; prova (asserção)=5; prova (exceção)=6
```

`test_nome_fora_do_padrao_fica_sempre_e_sem_vista` e `test_seco_que_promoveria_nao_tira_a_vista` passam na base: guardam o que a base já não fazia. As guardas deles no head (`bin/forge-copia:1040` e `:1044`) têm mutante que morreu.

## Mutação (CI do PR)
Run 51414649222, lida nos logs dos três jobs (merge de teste `1f728a853`: `9f40ad66` sobre a develop `1976c763`). Os 28 mutantes das três specs morreram.

| Spec (`tests/mutantes/`) | Job | Resultado no log |
|---|---|---|
| `v049-copia-selar-espera-vencida.json` | 158867616777 | 16 `morreu`, nas linhas 896 a 1048 |
| `v049-copia-selar-limpa-espera-3.json` | 158867616677 | 4 `morreu`, inclusive o novo do prazo (`:914`) |
| `v049-copia-selar-seco.json` | 158867616632 | 8 `morreu`, inclusive o atualizado da linha que diz a espera em escrita (`:1048`) |

`bin/forge-mutante --cobertura --base 7fbde4b0` dá como cobertas as linhas de guarda mudadas: 896, 901, 912, 914, 923, 1040, 1044 e 1048.

## Observações, sem achado
- Se o segundo rename da promoção falhar, a espera já está em `deps/` e a rodada cria uma vista sem espera. É sobra da P4.5, fora deste PR; visto por leitura, não executado.
- O merge com a develop `698e92a8a` não tem conflito (`git merge-tree`).
