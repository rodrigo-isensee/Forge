---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-atualizar-tropecos
commit: 4feaa6c1bdbd5003c1a931003429e8d8257e54ce
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 o comando de atualizar sem tropeços (ATUALIZAR-TROPECOS-DO-COMANDO, PR 1107, E14.1112, 1ª rodada)

Diff contra a develop (base df18e74d4170): `bin/forge-atualizar` (comando_forge, mudancas_nao_salvas/explicar_nao_salvas, marketplace_preso/explicar_preso), o mapa de `bin/forge-testes`, `tests/test_atualizar_tropecos.py` (7 testes), a spec `tests/mutantes/v048-atualizar-tropecos.json` (7 mutantes) e o M4 de `atualizar-sem-pergunta.json`.

- ci: 4feaa6c1bdbd5003c1a931003429e8d8257e54ce verde

`gh pr checks 1107` no head: suíte partes 1 a 10, `bateria (pareceres/passos/verificações longas/python 3.14)`, instalação, teto de pulados, árvore já provada e catraca (conferência) verdes; só `bateria (espera parecer)` pendente, como esperado.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Recusa dentro do Claude diz o comando do terminal: caminho completo e como instalar o atalho se ele não existe | `ForaDoPath.test_sem_o_atalho_a_recusa_da_o_caminho_completo_e_como_instalar` | atalho ausente | passou |
| Com o atalho executável, o comando curto `forge atualizar`, sem a dica de instalar | `ForaDoPath.test_com_o_atalho_a_recusa_da_o_comando_curto` | atalho presente | passou |
| Mudanças não salvas: lista os arquivos (versionados e novos), dá as 3 saídas (salvar, stash, descartar), sai 1 sem chamar o Claude | `NaoSalvas.test_lista_os_arquivos_e_diz_o_que_fazer` | 2 arquivos, sem "e mais" | passou |
| Mais de 20 arquivos: mostra 20 e conta o resto | `NaoSalvas.test_mais_de_vinte_mostra_vinte_e_conta_o_resto` | 25 arquivos (limite 20) | passou |
| A recusa da árvore suja vale também com `--sim` | `test_atualizar.AtualizarSemPergunta.test_arvore_suja_com_sim_recusa` (M4 reapontado) | `--sim` | passou |
| Marketplace presa em versão diferente da nova no settings do projeto: para antes de mexer, nomeia arquivo e versão, ensina a corrigir | `MarketplacePresa.test_presa_no_settings_do_projeto_para_antes_de_mexer` | sem chamada ao Claude, sem pontos de volta | passou |
| Idem no `settings.local.json` | `MarketplacePresa.test_presa_no_settings_local_tambem_para` | segundo arquivo | passou |
| Sem ref, ref igual à nova, ref que não é versão, fonte ilegível: segue | `MarketplacePresa.test_sem_ref_ou_na_versao_nova_segue` (4 subcasos) | vazio, igual, não-versão, fonte desconhecida | passou |

Rodada local: `python3 -m unittest tests.test_atualizar_tropecos tests.test_atualizar` = Ran 118 tests, OK (skipped=3; os 3 pulos são do `test_atualizar` existente, ver M1 abaixo). O oráculo de entrada de ambiente (`-I`) não vale para esses módulos: com `-I` o pacote `tests` não carrega (erro de importação, não do código).

## Vermelho antes do verde
```
vermelho: [1/1] test_atualizar_tropecos H 6.6 s, B 5.5 s; 16 s no total
vermelho: base=df18e74d4170 head=4feaa6c1bdbd módulos=test_atualizar_tropecos (restrito por --modulos)
revertidos à base: bin/forge-atualizar, bin/forge-testes, changelog.d/v048-atualizar-tropecos.md
...ForaDoPath.test_com_o_atalho_a_recusa_da_o_comando_curto · H=ok · B=falha · prova (asserção)
...ForaDoPath.test_sem_o_atalho_a_recusa_da_o_caminho_completo_e_como_instalar · H=ok · B=falha · prova (asserção)
...MarketplacePresa.test_presa_no_settings_do_projeto_para_antes_de_mexer · H=ok · B=falha · prova (asserção)
...MarketplacePresa.test_presa_no_settings_local_tambem_para · H=ok · B=falha · prova (asserção)
...MarketplacePresa.test_sem_ref_ou_na_versao_nova_segue · H=ok · B=ok · não prova (passa na base)
...NaoSalvas.test_lista_os_arquivos_e_diz_o_que_fazer · H=ok · B=falha · prova (asserção)
...NaoSalvas.test_mais_de_vinte_mostra_vinte_e_conta_o_resto · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=6
```
Saída 0. O único "não prova" é a guarda negativa (segue quando não há trava): por desenho passa na base; quem a prova são os mutantes AT-M4, AT-M5 e AT-M7, que a derrubam.

## Mutantes (`bin/forge-mutante`)
Conferência da lista contra o diff: `--cobertura --base origin/develop` lista as condições mudadas (linhas 43, 56, 74, 75, 298, 314) todas cobertas; a guarda velha da árvore suja (linha 247 da base) está isenta com motivo, pois virou `if nao_salvas:` (AT-M3 e M4).
```
forge-mutante: pedido=v048 rev=4feaa6c1bdbd spec=ca5f6a953ffc8feb08d0cd8afda65a21d84560274e988133e0a0131a3632ed43
AT-M1 · morreu · bin/forge-atualizar:43
AT-M2 · morreu · bin/forge-atualizar:56
AT-M3 · morreu · bin/forge-atualizar:298
AT-M4 · morreu · bin/forge-atualizar:72
AT-M7 · morreu · bin/forge-atualizar:74
AT-M5 · morreu · bin/forge-atualizar:75
AT-M6 · morreu · bin/forge-atualizar:314
```
Spec `atualizar-sem-pergunta` (reapontada no M4):
```
forge-mutante: pedido=atualizar-sem-pergunta rev=4feaa6c1bdbd spec=9f44c2ebd10db897c3ee634cff44634397d192c15eb4003674c6c1490d513868
M1 · sem veredito · bin/forge-atualizar:282 · teste declarado pulado: tests.test_atualizar.AtualizarSemPergunta.test_claude_ancestral_com_sim_recusa
M2..M12 · morreram (M4 · morreu · bin/forge-atualizar:298)
```
M1 sem veredito: o teste que o mata é pulado no sandbox (`/proc` de outro namespace), ambiente e não código. Não vale como morto aqui; o M1 não é guarda mudada por este diff (linha 282 só trocou a mensagem), e o CI (suíte verde, teto de pulados verde) roda o teste fora do sandbox. Os demais 11 morreram, inclusive o M4 reapontado.

## Achados
- A1 (recomendado) bin/forge-atualizar:52 · `mudancas_nao_salvas` pega o último campo do `git status --porcelain`: renomeação sai como `a -> b` (mostra só o destino) e nome com espaço ou acento vem entre aspas. Só afeta a lista exibida, não a guarda; vira cartão.
