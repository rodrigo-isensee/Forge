---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-base-objetos
commit: 1f75458474f3e49727858ac4cd7406f4f93db708
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (COPIA-BASE-OBJETOS, corte C1 do COPIA-LEVE-DISCO, PR 1487)

Plano a partir do desenho (`docs/arquitetura/copia-leve-disco.md`, tabela "Ataques antes do código", linhas C1) e do pedido E1.2151; testado o diff do head 1f754584 contra a base ac9fee9e (`bin/forge-copia`, `bin/forge-testes`, `tests/test_forge_copia_base.py`, 3 specs de mutantes, a spec de varrer-seco ajustada, changelog).

- ci: 1f75458474f3e49727858ac4cd7406f4f93db708 verde

Comentário: `gh pr checks 1487` no head: todos os checks concluídos e verdes (10 partes da suíte, instalação, catraca (conferência), árvore já provada, teto de pulados, verificações longas); pendentes só `bateria (espera parecer)`, que espera os pareceres.

## Achados
- A1 (bloqueante) bin/forge-copia:789 · o teto de tempo do git fora do sandbox não tem teste: tirar `timeout=TETO_BASE_S` deixa os 15 testes verdes (o falso troca o subprocess inteiro e levanta TimeoutExpired sem olhar o argumento). Teste: o falso afirma o `timeout` recebido igual a TETO_BASE_S.
- A2 (recomendado) bin/forge-copia:803 · trocar `realpath` por `abspath` (aqui e em :782) sobrevive: nenhum teste põe XDG_STATE_HOME como link para dentro do que o sandbox deixa escrever; o ataque 1 só é provado com caminho direto. Teste com link.
- A3 (recomendado) bin/forge-copia:779 · tirar o `settings.json` do Forge da lista (só o do repositório) sobrevive: o teste de allowWrite usa só o do repositório. Teste com o allowWrite no settings do Forge.
- A4 (recomendado) bin/forge-copia:815 · tirar `O_NOFOLLOW` da trava sobrevive: os testes de link cobrem objetos, base e .novo, não o `.trava`. Acrescentar o `.trava` como link na lista do teste de link.
- A5 (recomendado) bin/forge-copia:837 · `--prune` no fetch sobrevive, embora o texto do código e do desenho digam "sem prune". Sem efeito no disco (só ref some), mas a promessa não tem teste: afirmar a ausência de `--prune` no comando gravado.

## Critério → teste → resultado
Os "CA" do pedido E1.2151 são os 6 ataques do C1 no desenho, a base pela metade e a recusa dentro do sandbox.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ataque 1: estado dentro do allowWrite recusa com o motivo | `Ataques.test_estado_dentro_do_allow_write_recusa_com_o_motivo`, `test_allow_write_do_repositorio_vale_e_item_que_nao_e_texto_e_ignorado`; sondado no binário real com XDG no repositório e com link para o repositório: rc 2, nada criado | pasta do repositório, da `.forge-contrib`, allowWrite do repositório, item não textual; link: sem teste (A2) e settings do Forge sem teste (A3) | passou |
| Ataque 2: URL fora da lista positiva (`ext::`, `file://`, `git@`, ssh, host parecido, `..`, http, espaço) | `Ataques.test_url_fora_da_lista_positiva_recusa_sem_rodar_git` | 10 URLs, `core.sshCommand` armado e não executado, nenhum git na URL; `fullmatch` guardado por mutante | passou |
| Ataque 3: base de outro repositório | `Ataques.test_base_de_outro_repositorio_recusa` | `remote.origin.url` da base diferente: rc 2, nenhum fetch | passou |
| Ataque 4: base, `objetos/` ou `.novo` como link | `Ataques.test_link_na_base_em_objetos_ou_no_novo_recusa_sem_tocar_o_alvo` (6 combinações, `--atualizar` e `--desligar`) | alvo do link intacto; `.trava` como link sem teste (A4) | passou |
| Ataque 5: `--atualizar` dentro do sandbox | `Ataques.test_dentro_do_sandbox_recusa_sem_base_pela_metade`; sondado no binário real neste sandbox (rc 2, sem pasta de estado nova) | rc 2, pasta de estado não criada | passou |
| Ataque 6: interrupção no primeiro clone | `Ataques.test_novo_de_uma_criacao_interrompida_sai_na_proxima`, `test_clone_que_falha_ou_estoura_o_teto_nao_deixa_base_nem_novo` | `.novo` apagado antes; clone que falha ou estoura o teto não deixa base nem `.novo`; o rename só no sucesso | passou |
| Base pela metade | os dois testes do ataque 6 e `test_pasta_de_estado_que_nao_se_escreve_recusa`, `test_outra_atualizacao_rodando_recusa` | falha de trava, trava ocupada | passou |
| Criar, atualizar e apagar | `Atualizar.test_cria_a_base_nua_com_os_objetos_do_origin_e_sem_gc`, `test_de_novo_traz_o_commit_novo_do_origin`, `test_fetch_que_falha_ou_estoura_o_teto_avisa_e_a_base_segue`, `test_desligar_apaga_a_base` | base nua, gc.auto 0, maintenance off, ambiente positivo, fetch que falha mantém a base; o argumento do teto não é conferido (A1) | passou |
| Opções do modo `base` | `Opcoes.test_base_pede_um_so_modo_e_nenhum_destino` | nenhum, os dois, com destino, nos outros modos | passou |

## Cenários e resultado real
- Módulo à mão: `python3 -m unittest tests.test_forge_copia_base`: 15 testes, OK. A suíte inteira roda só no CI (verde no head, acima).
- Vermelho antes do verde (`R-QA`), rodado por mim:

```
vermelho: base=ac9fee9e3e48 head=1f75458474f3 módulos=test_forge_copia_base (restrito por --modulos)
revertidos à base: bin/forge-copia, bin/forge-testes, changelog.d/v049-copia-base-objetos.md
contagem: prova (exceção)=15
```
  Os 15 testes passam no head e caem na base (rc 0).
- Mutantes declarados (3 specs, 19 mutantes), `bin/forge-mutante` com as três specs, rc 0, rev=1f75458474f3, todos "morreu" (inclusive as linhas 782, 811 e 833, mortas por erro do teste declarado com o controle verde):

```
forge-mutante: pedido=v049 rev=1f75458474f3 spec=897794342363d8f6... spec=b0258cc9cd2647871d3a... spec=5007ce251550dad7...
bin/forge-copia:874, 876, 878, 796, 801, 801, 805, 811, 817, 816, 835, 840, 841, 845, 791, 829, 782, 833, 840: morreu
rc=0
```
  `bin/forge-mutante --cobertura --base ac9fee9e3e48` lista todas as condições mudadas como cobertas, e o ajuste da spec varrer-seco-2 (a condição de destino agora aceita `base`) também.
- Mutantes meus, fora da lista do autor, cada um numa cópia em `$TMPDIR` rodando o módulo (16 trocas): morreram o `.novo` sem apagar, o rename trocado por cópia, o `--bare`/`--dissociate` removidos, o ambiente sem `-i`, o protocolo sem https, o `raiz()` fora dos livres, o `rmtree` do `--desligar`. Sobreviveram: o teto (A1), `abspath` (A2), settings do Forge (A3), `O_NOFOLLOW` da trava (A4), `--prune` (A5). Equivalentes aceitos: o segundo `SEM_GC` do clone (o top-level já o põe; a config fica igual) e `--reference` no lugar de `--reference-if-able` (o principal sempre existe aqui).
- Acessibilidade e E2E: não se aplicam (ferramenta de linha de comando; a stack não tem tela).
- Janela de carga (cgroup, `cpu.stat`; sem `cpu.pressure`): início `nr_throttled` 91376, `throttled_usec` 10923464703; fim `nr_throttled` 91535, `throttled_usec` 10927370281. O forge-mutante mediu load1/nproc 0.00 (teto 0.75) e 13,2 GB livres: rodada sob folga.
- Fora do que o teste cobre (de segurança, E1.2152): objetos vindos do repositório principal, que o agente escreve, copiados sem `fsck` para a base compartilhada.

## Conclusão
Os 6 ataques do C1, a base pela metade e a recusa dentro do sandbox estão provados por teste (vermelho na base, verde no head) e por 19 mutantes mortos. Reprovado só por A1: o teto de tempo do git fora do sandbox não tem teste, é uma linha de teste. A2 a A5 viram cartão depois do merge.
