---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-release-pedido-janela
commit: d0ca7cf8e6a91ccf4bed7b26075897de9db3a736
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 (PR 1361, janela da retro dos erros na E2.5, E1.1167)

1ª rodada, classe C, head d0ca7cf8. Li o diff 572c8ee3..d0ca7cf8 contra o corpo do PR: `janela_da_retro` em `scripts/abrir-pedido-release.py` (lê `forge_erros.anterior` e `forge_erros.retro`), mapa de `bin/forge-testes`, guarda C-2 de `tests/test_reval_delta.py`, 4 testes novos, spec de 4 mutantes e fragmento do changelog.

- ci: d0ca7cf8e6a91ccf4bed7b26075897de9db3a736 verde

Leitura do CI (`gh pr checks 1361`, depois das 10 partes da suíte): tudo `pass` fora `bateria (espera parecer)`, que aguarda este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ataque 1: a janela começa no fim da retro anterior | `test_ataque_1_janela_comeca_no_fim_da_retro_anterior` | início (09:20) não vaza | passou |
| Ataque 2: retro anterior ilegível vira `janela não lida: <motivo>`, rc 0 | `test_ataque_2_retro_anterior_ilegivel_abre_com_janela_nao_lida` | retro sem a linha `Janela:` | passou |
| Ataque 3: sem retro anterior pede o início | `test_ataque_3_sem_retro_anterior_pede_o_inicio` | só a retro da própria versão | passou |
| Ataque 4: fim no futuro nunca vira data | `test_ataque_4_fim_no_futuro_vira_janela_nao_lida` | fim em 2999 | passou |
| Guarda C-2 do TEXTO (citações de `docs/retrospectivas/`) | `tests.test_reval_delta` | contagem 3 e 2, todas `prosa` | passou |

## Cenários e resultado real
- Afetados à mão: `python3 -m unittest tests.test_abrir_pedido_janela tests.test_abrir_pedido_release tests.test_reval_delta` → `Ran 26 tests ... OK`.
- Vermelho antes do verde (`bin/forge-testes --vermelho 572c8ee3 --modulos test_abrir_pedido_janela`, rodado por mim): `vermelho: base=572c8ee3e4cd head=5f44b74d8061 módulos=test_abrir_pedido_janela`; os 4 testes `H=ok · B=falha · prova (asserção)`; `contagem: prova (asserção)=4`.
- Mutação: `bin/forge-mutante tests/mutantes/v049-release-pedido-janela.json` recusou pela carga: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`. Pela decisão do time (11:11), não rodei à mão e apoio o veredito no log do autor `/tmp/claude-0/forge-mutantes-v049-melhoria-v049-release-pedido-janela-tech-lead.log` (`rev=d0ca7cf8e6a9`, RPJ-M1 a M4 `morreu`, `rc=0`). Li cada mutante contra o teste que o mata:
  - RPJ-M1 (`fim` por `inicio`): o teste 1 exige `22:30` e nega `09:20`; cai.
  - RPJ-M2 (`janela não lida` por `raise Recusa`): o pedido não abre (rc 2); os testes 2 e 4 exigem rc 0; caem.
  - RPJ-M3 (`anterior is None` por `False`): o teste 3 exige o texto "sem retro anterior"; cai.
  - RPJ-M4 (`isinstance(retro, str)` por `False`): o teste 2 passaria a ler o motivo como dict e quebra; cai.
  Nenhum é equivalente nem sobrevive pela leitura.
- Lista contra o diff: as guardas novas são `anterior is None` e `isinstance(retro, str)`, com M3 e M4; `--cobertura --base 572c8ee3` lista só M3 e M4 como `declarado, não provado` (a prova é o log acima), sem condição sem mutante.
- Janela de carga: `cpu.pressure` não existe; `cpu.stat` do início ao fim das rodadas locais: `usage_usec` 31556860572 para 31562697792, `nr_throttled` 57162 sem mudança, `throttled_usec` 11819517989 sem mudança. Sem E2E nem medida de velocidade nesta entrega.
- Abuso: sem gatilho de modelo de ameaças nesta entrega (segurança em paralelo); o script carrega `bin/forge_erros.py` só pelo `__file__`.
- Nenhum bug aberto.
