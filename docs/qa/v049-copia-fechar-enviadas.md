---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-fechar-enviadas
commit: 32522593bed65d53042cbaed61f83696ae92835c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049, revalidação da volta E1.2349 (PR #1513, E1.2359)

Revalidação incremental no Revisar-sha `32522593`, em cópia própria (`forge-copia clone --revisao`), só no delta que `forge-check parecer delta docs/qa/v049-copia-fechar-enviadas.md` lista (intervalo `ebc7d349..32522593`): `scripts/jarvis`, `scripts/jarvis-forge`, `tests/mutantes/v049-copia-fechar-enviadas-2.json`, `tests/test_jarvis_forge_limpeza.py` e `tests/test_jarvis_limpa_wt.py`. Fora desse delta nada foi relido. A volta fecha os achados A1 e A2 do parecer anterior (reprovado em `c90d2245`): a conta do resto do teto passa a `10#$teto_limpeza` nos dois atalhos.

- ci: 32522593bed65d53042cbaed61f83696ae92835c verde
Os checks do `pull_request` do `32522593` estão concluídos e verdes (suíte 1 a 10 de 10, teto de pulados, instalação, as três specs de mutação, parecer-review aprovado), fora `bateria (espera parecer)`, `pareceres` e `catraca`, que esperam o parecer. O head do PR avançou depois para `36221425`, cujo diff contra o `Revisar-sha` está só em `docs/reviews/`.

## Critério → teste → resultado
Pedido de controle do Forge, sem `CA-n`; a obrigação é a fronteira que o parecer anterior apontou: teto com zero à esquerda e dígito 8 ou 9 (octal inválido) e 010 (octal válido, 8 s).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `FORGE_LIMPEZA_TETO=080` não derruba o fechar: rc do claude preservado e as duas limpezas rodam (`jarvis`) | `tests.test_jarvis_limpa_wt.LimpaAoFechar.test_teto_080_fecha_com_o_rc_do_claude_e_as_duas_limpezas` | zero à esquerda com 8 ou 9 | passou; caiu na base `c90d2245` |
| idem no `jarvis-forge` | `tests.test_jarvis_forge_limpeza.Limpeza.test_teto_080_fecha_com_o_rc_do_claude_e_as_duas_limpezas` | idem | passou; caiu na base |
| `010` é 10 s no `--enviadas`, não 8 (`jarvis`) | `tests.test_jarvis_limpa_wt.LimpaAoFechar.test_teto_010_e_dez_segundos_no_enviadas` | zero à esquerda com octal válido | passou; caiu na base |
| idem no `jarvis-forge` | `tests.test_jarvis_forge_limpeza.Limpeza.test_teto_010_e_dez_segundos_no_enviadas` | idem | passou; caiu na base |

O relaxamento de `(6, 7)` para `(5, 6, 7)` em `test_o_enviadas_recebe_o_que_sobrou_do_teto` (nos dois arquivos) cobre o arredondamento do `SECONDS` sob carga; a fronteira continua fechada (teto 9, sono de 2,3 s, sobra de 5 a 7 s; 9 ou mais faria o teste cair). Não há `skip` nos testes novos.

## Vermelho antes do verde (os testes de 080 e 010)
Comando: `bin/forge-testes --vermelho c90d2245 --modulos test_jarvis_forge_limpeza,test_jarvis_limpa_wt`, saída 0.

```
vermelho: base=c90d2245e047 head=32522593bed6 módulos=test_jarvis_forge_limpeza,test_jarvis_limpa_wt (restrito por --modulos)
tests.test_jarvis_forge_limpeza.Limpeza.test_teto_010_e_dez_segundos_no_enviadas · H=ok · B=falha · prova (asserção)
tests.test_jarvis_forge_limpeza.Limpeza.test_teto_080_fecha_com_o_rc_do_claude_e_as_duas_limpezas · H=ok · B=falha · prova (asserção)
tests.test_jarvis_limpa_wt.LimpaAoFechar.test_teto_010_e_dez_segundos_no_enviadas · H=ok · B=falha · prova (asserção)
tests.test_jarvis_limpa_wt.LimpaAoFechar.test_teto_080_fecha_com_o_rc_do_claude_e_as_duas_limpezas · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=41; prova (asserção)=4
```

Os quatro testes novos provam; nenhum teste cai no HEAD. Os 41 que passam na base são os anteriores, intactos.

## Mutação (a linha da conta)
Comando: `bin/forge-mutante --base c90d2245 tests/mutantes/v049-copia-fechar-enviadas-2.json`, saída 0. O primeiro disparo recusou o semáforo da máquina (sandbox sem a pasta da máquina) e seguiu pela folga medida, sem contornar a trava. Linha `base=`:

```
base=c90d2245e04756f0755781e17ab39c04d3b5a0fe mb=c90d2245e04756f0755781e17ab39c04d3b5a0fe rev=32522593bed65d53042cbaed61f83696ae92835c
morreu · scripts/jarvis:133 (conta do resto sem o 10#)
morreu · scripts/jarvis-forge:132 (conta do resto sem o 10#)
```

Os dois mutantes do delta, um por atalho (a conta do resto sem o `10#`, um por atalho, cada um com os dois testes de 080 e 010 declarados) morreram; 0 sobreviventes, 0 sem veredito. As linhas de guarda mudadas no delta são só essas duas, ambas com mutante; os demais mutantes da spec seguem o resultado do parecer anterior (mesma linha de guarda, fora do delta) e o job `mutação (specs do diff)` do CI, nas três specs, está verde no head.

## Janela de carga
`cpu.pressure` não existe neste cgroup; pelo `cpu.stat`: início `usage_usec 250696883690`, fim `251137369402`; `throttled_usec` fim `38272032730`. A máquina estava folgada (`load1/nproc 0.00`).

## Afrouxa regra
Nada novo no delta: o relaxamento de intervalo acima não afrouxa regra, só o arredondamento do tempo medido.
