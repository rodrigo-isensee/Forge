---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-trava-ready-prazo
commit: 48f0457635350e050282fb44f2cfbc8b21bfbf6d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049-trava-ready-prazo (E1.1175, TRAVA-PR-READY-PRAZO-3S)

- ci: 48f0457635350e050282fb44f2cfbc8b21bfbf6d verde

Classe C (controle: `hooks/parecer.py`). Diff 572c8ee3..48f04576: o `gh pr ready` entra em `COMANDOS_DO_PRAZO_LONGO` e ganha o prazo longo do merge (7,5 s); a decisão (`pronto_de_pr`, `verificar`) não muda. Não afrouxa regra (R-REVIEW decide igual; o prazo vencido recusa).

## Critério → teste → resultado
O cartão não tem `CA-n`; os critérios são os quatro ataques do pedido mais o caso do argumento.
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| ready aprovado e lento (4 s) passa, vigia 3 s e depois 7,5 s | `test_ataque_1_ready_aprovado_e_lento_passa` | entre 3 s e 7,5 s | passou; vermelho na base |
| reprovado ou sem parecer segue recusado pelo conteúdo | `test_ataque_2_parecer_reprovado_ou_faltando_segue_recusado` | conteúdo recusado, não só prazo | passou; vermelho na base |
| prazo longo vencido recusa | `test_ataque_3_prazo_longo_vencido_segue_recusando` | 7,5 s exato e 8,5 s | passou; vermelho na base |
| outro head ou escritor fora da ferramenta não decide | `test_ataque_4_gravado_de_outro_head_ou_fora_da_ferramenta_nao_libera` | atalho forjado | passou; vermelho na base |
| `ready` como argumento ou heredoc fica com 3 s | `test_so_o_gh_pr_ready_como_comando_ganha_o_prazo_longo` | só palavras de comando | passou; vermelho na base |

Nada recusado por conteúdo passa: os ataques 2 e 4 recusam com a mensagem de conteúdo (`reprovou`, `nenhum parecer em`), sem depender do prazo. Prazo vencido recusa: ataque 3.

## Vermelho antes do verde
Rodado por mim, no head 542211d2 (pareceres de review e segurança sobre 48f04576):
```
$ bin/forge-testes --vermelho 572c8ee3 --modulos test_trava_ready_prazo
vermelho: base=572c8ee3e4cd head=542211d2ad92 módulos=test_trava_ready_prazo (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-trava-ready-prazo.md, docs/reviews/..., docs/security/..., hooks/_comum.py, hooks/parecer.py, tests/apoio_volta_unica.py, tests/provas/v0479-corpus-custo.md
mantidos no HEAD: tests/mutantes/v0456-e4a.json, tests/mutantes/v049-trava-ready-prazo.json, tests/test_trava_ready_prazo.py
(5 testes) H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=5   (rc=0)
```

## Mutação
Cobertura contra o diff (`bin/forge-mutante --cobertura --base 572c8ee3`): a única condição mudada, `hooks/parecer.py:68`, está coberta por E4A-3, E4A-4 e M1; o conjunto em `parecer.py:52` por M2. Sem linha de guarda sem mutante.

Minha rodada de `bin/forge-mutante tests/mutantes/v049-trava-ready-prazo.json` foi recusada pela carga, sem executar nada: o semáforo da máquina saiu 3 e a máquina estava acima do teto (load1/nproc 1.00, teto 0.75). Pela decisão do time (histórico, 11:11), registro a recusa e apoio o veredito no log do autor, `/tmp/claude-0/forge-mutantes-v049-melhoria-v049-trava-ready-prazo-tech-lead.log` (1.ª linha `head=48f0457635350e050282fb44f2cfbc8b21bfbf6d`, `rc-v049-trava-ready-prazo=0` e `rc=0`), lido mutante a mutante contra o teste que o mata; não rodei mutantes à mão:
- M1 (`parecer.py:68`, volta à comparação só com merge): morreu; o teste que o mata é `test_ataque_1`, que exige rc 0 com o ready em 4 s.
- M2 (`parecer.py:52`, tira ready do conjunto): morreu; `test_so_o_gh_pr_ready_como_comando...` exige o casamento do ready.
- E4A-1, E4A-2, E4A-6 (linhas 64 e 67: heredoc, comentário, dúvida): morreram; `test_prazo_do_merge` e `test_merge_de_pr_na_duvida_fica_com_o_prazo_comum` seguem guardando que menção em argumento ou heredoc fica com 3 s.
- E4A-3, E4A-4, E4A-5 (linha 68: negação, any/all, retorno None): morreram pelos mesmos dois testes. Os `de` de E4A-3 e E4A-5 foram realinhados ao texto novo (AR-12) e a rodada os aplicou sem erro de spec.
Nenhum sobrevivente.

## Janela de carga
Cgroup sem `cpu.pressure`; `cpu.stat` no início da minha rodada: usage_usec 31023183122, nr_throttled 57105, throttled_usec 11817337098; no fim: usage_usec 31049016634, nr_throttled 57106, throttled_usec 11817338302. Praticamente sem estrangulamento na janela (1 período, 1,2 ms). O vermelho levou 5 s.

## CI
`gh pr checks 1362`: tudo verde, exceto `bateria (espera parecer)` pendente (espera este parecer, como bateria, catraca e bateria (pareceres)). Os check-runs do sha 48f04576 não trazem conclusão fora de success e skipped. Suíte em 10 partes, teto de pulados, instalação e catraca (conferência): verdes. Não rerrodei a suíte.

## Outros pontos conferidos
- `gh -R dono/repo pr ready` fica com 3 s (declarado no PR: na dúvida, menos tempo); prazo a mais nunca libera.
- `tests/apoio_volta_unica.py` +812 passos e `tests/provas/v0479-corpus-custo.md`: coerentes entre si (7172023 + 812 = 7172835), na alçada de +0,5% declarada.
- `bin/forge-testes`: `test_trava_ready_prazo` entra no mapa `FORGE_CHECK`, pois o teste carrega o `forge-check`.
- Sem teste pulado nem instável; sem bug aberto.
