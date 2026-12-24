---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-recusa-causa
commit: 8dc1a9d34dd970f256a7091f4f35028098cb0ab0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-24
---
# QA: v049 (E1.3782, PR 1712, a recusa sem a vez aconselha pela causa medida)

Diff `9ed04c851...8dc1a9d34` lido: `bin/forge-mutante` (`teto_sem_vez` monta o conselho ao lado de cada causa; a `main` só imprime), `tests/test_forge_mutante_teto.py` (5 testes novos), a spec nova, a spec vizinha do semáforo (duas âncoras) e o fragmento do changelog.

- ci: 8dc1a9d34dd970f256a7091f4f35028098cb0ab0 verde
Check-runs do head lidos na API: as 10 partes da suíte, instalação, teto de pulados, verificações longas, `bateria`, `catraca` e a mutação das duas specs do diff em `success`; os demais `skipped`.

afrouxamento real: não. A condição da recusa, a medida, o teto, o piso e o código 2 são os mesmos; mudam o texto do conselho e o lugar onde ele é montado. O `scripts/placar-mutacao.py` segue reconhecendo a mensagem nova como recusa (conferido com quatro mensagens reais).

## Achados
- A1 (recomendado) bin/forge-mutante:1962 · com 3,97 GB livres a recusa diz "memória 4.0 GB livres abaixo do mínimo 4.0" e manda esperar haver ao menos 4.0 GB: o arredondamento esconde quanto falta (reproduzido; o formato do valor é anterior ao diff).

## Critério → teste → resultado
| Critério (cartão MUTANTE-RECUSA-POR-CARGA-E-SEMAFORO) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só a carga manda esperar a carga | `test_conselho_so_carga_fica_como_estava` | 0,75 por núcleo | passou |
| CPU do cgroup não manda esperar a carga | `test_conselho_so_cgroup_nao_manda_esperar_a_carga` | estrangulado | passou |
| Falta de memória não manda esperar a carga | `test_conselho_so_memoria_nao_manda_esperar_a_carga` | abaixo de 4,0 GB, `/proc` e cgroup | passou |
| Duas causas dão os dois conselhos | `test_conselho_carga_e_memoria_juntas`, `test_conselho_cgroup_e_memoria_juntos` | as duas acima do teto | passou |
| O código 2 não muda e a rodada não começa | `recusou` (usado nos cinco) | rc 2 | passou |

## Cada causa na mensagem real
Ferramenta de verdade, hook `pesado --rodada` de verdade, `/proc` e cgroup falsos. Sem carga gerada na máquina.

| Situação | rc | Final da mensagem |
|---|---|---|
| carga 10,00 por núcleo (também na borda 0,75) | 2 | "tente de novo quando a carga baixar." |
| carga 0,72 | 0 | segue com aviso de folga |
| memória 1,0 ou 3,9 GB (`/proc`) e 1,5 GB (cgroup, com load alto no `/proc`) | 2 | "quando houver ao menos 4.0 GB de memória livres." |
| memória 4,0 GB | 0 | segue com aviso de folga |
| CPU estrangulada no cgroup | 2 | "quando os processos deste container usarem menos CPU." |
| carga e memória | 2 | "quando a carga baixar e houver ao menos 4.0 GB de memória livres." |
| cgroup e memória | 2 | "quando os processos deste container usarem menos CPU e houver ao menos 4.0 GB de memória livres." |
| só o semáforo (saiu 3 ou prazo vencido), com folga | 0 | não recusa: a rodada segue sem a vez |

O semáforo nunca recusa sozinho: entra como o motivo de medir a máquina, e o conselho é o do que a medida achou. Os conselhos da tabela estão certos para a causa.

## Testes e vermelho antes do verde
`python3 -m unittest test_forge_mutante_teto test_placar_recusa_folga test_placar_duracao`: 38 testes, OK.

`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 9ed04c8512bf1472ae2eff9960f0cc1a3ba170f1 --modulos test_forge_mutante_teto` (o head local tinha, além do revisado, só o parecer de review):
```
vermelho: base=9ed04c8512bf head=3ba2037ee729 módulos=test_forge_mutante_teto (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-mutante-recusa-causa.md, docs/reviews/v049-mutante-recusa-causa.md
...TetoSemAVez.test_conselho_carga_e_memoria_juntas · H=ok · B=falha · prova (asserção)
...TetoSemAVez.test_conselho_cgroup_e_memoria_juntos · H=ok · B=falha · prova (asserção)
...TetoSemAVez.test_conselho_so_cgroup_nao_manda_esperar_a_carga · H=ok · B=falha · prova (asserção)
...TetoSemAVez.test_conselho_so_memoria_nao_manda_esperar_a_carga · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=19; prova (asserção)=4
```
O teste de "só carga" passa na base, como esperado: ele guarda o comportamento que não muda.

## Mutantes
`bin/forge-mutante --cobertura --base 9ed04c851... --rev 8dc1a9d34...`: nenhuma condição mudada sem mutante (saiu só `spec editada` da spec vizinha, rc 0).

`bin/forge-mutante tests/mutantes/v049-mutante-recusa-causa.json`, rc 0 (os mutantes vão pela guarda):
```
forge-mutante: pedido=v049-mutante-recusa-causa rev=3ba2037ee729 spec=5cddac2c6165ac98066ac617d81dc474e4e4ce9bd05482c6cc6ea1d8ccb2fee7
morreu · bin/forge-mutante:1956 (conselho do cgroup)
morreu · bin/forge-mutante:1960 (só a memória não traz o conselho da CPU)
morreu · bin/forge-mutante:1960 (a CPU no teto entra na causa e no conselho)
morreu · bin/forge-mutante:1961 (memória folgada fora da causa)
morreu · bin/forge-mutante:1963 (memória abaixo do mínimo entra no conselho)
```

`bin/forge-mutante tests/mutantes/v049-mutante-semaforo-real.json tests/mutantes/v049-mutante-semaforo-real-2.json`, rc 0: os 12 morreram (linhas 1897, 1899, 1903, 1905, 1907, 1912, 1915, 1917, 1951, 1952, 1960 e 1961); os das linhas 1899 e 1903 por erro do teste declarado, com o controle verde.

**Morrem pelo teste certo?** Sim. Cada mutante das três specs foi também aplicado à mão numa cópia descartável, com o controle verde:
- Spec nova: cada teste declarado cai por asserção sobre a mensagem. A guarda do conselho do cgroup derruba os dois testes de cgroup; a do conselho da CPU indevido derruba só o de "só memória"; as outras três derrubam o declarado e pelo menos mais um.
- Spec vizinha: as duas âncoras reescritas (a carga e a memória na causa) derrubam `test_anon_mais_kernel_apertado_recusa_com_a_causa`, a primeira porque a CPU aparece na causa e a segunda porque a memória some dela.
- Os demais caem no teste declarado por asserção ou pelo valor ausente que a guarda retirada produz.

## Bordas sem defeito
- Sem medida (sem `loadavg` ou sem `meminfo`), a rodada segue com aviso: coberto por `test_sem_medida_segue_com_aviso`, sem mudança neste diff.
- O corte de 200 caracteres do placar e a falta de teste ligando a mensagem real a ele já estão no parecer de review; não repito como achado.
