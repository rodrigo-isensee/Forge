---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-atalho
commit: 3f38d1b173eed72206ccf9b22195ababb727c551
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 (PR 1642, atalhos jarvis e jarvis-forge soltam as cópias entregues, E1.3255)

1ª rodada, head 228758fd (Base-sha 7c1ae84b). Escopo: o diff contra a base, em `scripts/jarvis`, `scripts/jarvis-forge`, `bin/forge-testes` (mapa), `tests/test_jarvis_soltar.py` (novo, 14 testes), `tests/test_jarvis_limpa_wt.py` e as specs de `tests/mutantes/` (2 novas e 7 realinhadas ao texto novo). Obrigações: o texto do fragmento `changelog.d/v049-copia-apaga-atalho.md` e as guardas do corte A3 do COPIA-APAGA-AO-ENVIAR.

- ci: 228758fd95e4c2fadcb532f0e962dd7e4d4d0d3b verde (1.ª rodada)
- ci: 3f38d1b173eed72206ccf9b22195ababb727c551 verde via 4c782e9d8d3db391003f2be4db65da4c6e5bd53f

CI lido em `gh pr checks 1642` (run 50911508358, headSha igual ao `commit:`): as 10 partes da suíte, instalação, passos, pareceres, verificações longas, teto de pulados e os 10 jobs de mutação das specs do diff, todos pass; só pendente o `bateria (espera parecer)`, que espera este parecer.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| passada só com fila arquivo regular, sem link, não vazia | `test_sem_fila_vazia_link_ou_pasta_nao_chama` (Projeto e Forge) | fila ausente, vazia, link, pasta | passou |
| uma chamada por passada e a final antes do `varrer --apagar` | `test_fila_com_linha_chama_uma_vez_por_passada_e_a_final_antes_do_varrer` | ordem das chamadas no fechar | passou |
| fechar mata o laço e a passada em curso | `test_fechar_mata_o_laco_e_a_passada_em_curso_e_roda_a_final` | grupo de processos | passou |
| um laço só atravessa as reaberturas | `test_um_laco_so_atravessa_as_reaberturas` | LACO-SUPERVISOR | passou |
| `FORGE_SOLTAR_S` fora de 60 a 3600 ou não numérico volta a 600 | `test_forge_soltar_s_invalido_volta_a_600` | 59, 60, 3600, 3601, octal, texto | passou |
| `FORGE_LIMPEZA=0` não cria laço | `test_forge_limpeza_0_nao_cria_laco` | opt-out | passou |
| saída só em `soltar-<projeto>.log`, nunca na tela | `test_saida_no_registro_e_nao_na_tela` | stdout e stderr do atalho | passou |
| vigente sem o modo `--entregues` não chama (jarvis-forge) | `test_vigente_sem_o_modo_nao_chama` | cópia vigente antiga | passou |
| o varrer do fechar segue com o teto e o resto (regressão) | `tests/test_jarvis_limpa_wt.py` (+11 linhas) e specs realinhadas | teto, base 10 | passou (CI) |

## Cenários e resultado real
- Testes do diff, rodados à mão na cópia de revisão: `python3 -m unittest tests.test_jarvis_soltar`: Ran 14 tests, OK (10,5 s).
- Vermelho antes do verde: o `bin/forge-testes --vermelho` estourou o prazo de 500 s sob carga (sem veredito, não vale como vermelho). Feito à mão: `test_jarvis_soltar.py` do head contra `scripts/jarvis` e `scripts/jarvis-forge` da base, um teste por vez, numa cópia em `$TMPDIR`: caem 14 de 16 execuções por classe (Projeto e Forge): fechar_mata, fila_com_linha, saida_no_registro, sem_fila_vazia_link, um_laco_so, vigente_sem_o_modo, forge_soltar_s_invalido (erro). Só `test_forge_limpeza_0_nao_cria_laco` passa na base, como esperado (a base não tem laço a desligar); ele é guardado pelos mutantes do `FORGE_LIMPEZA`.
- Mutantes: `bin/forge-mutante --cobertura --base 7c1ae84b` lista as guardas do diff como cobertas pelas 16 declaradas em `tests/mutantes/v049-copia-apaga-atalho.json` e `-2.json`. Rodada local não feita pela carga; vale o job do CI no mesmo sha (`mutação (specs do diff)`, pass para as duas specs novas e para as 7 realinhadas: copia-fechar-enviadas-2, copia-leve-c4-2, jarvis-limpa-wt, -2 e -3, limpeza-jarvis-forge e -2). Os mutantes realinhados de outras specs continuam mortos pelo teste declarado (jobs pass; os trechos `de` só ganharam contexto para seguir únicos no texto novo, sem trocar o teste que os mata).
- Mutação manual extra: tirar o `trap parar_soltar EXIT` e a chamada `parar_soltar` antes do `limpar_ao_fechar` do `jarvis-forge`, os dois textos que a cobertura lista sem mutante, derruba `test_jarvis_soltar.Forge` (1 falha): morre.
- Janela de carga (cgroup, sem `cpu.pressure`; `cpu.stat`): início usage_usec 34795404227, nr_throttled 35170, throttled_usec 2069418720; fim usage_usec 36054632144, nr_throttled 35623, throttled_usec 2085509651. Carga alta (453 períodos limitados); por isso o prazo do `--vermelho` estourou e a mutação ficou no CI.

## Revalidação (volta 1, E1.3258, delta 228758fd..3f38d1b1)

`forge-check parecer delta`: revalida sim; no domínio `scripts/jarvis`, `scripts/jarvis-forge`, `tests/test_jarvis_soltar.py` e as specs `-3` e `-4`.

| Obrigação do delta | Teste / mutante | Resultado |
|---|---|---|
| A1 (trap e `parar_soltar` sem mutante) | M25 a M28 (`-4.json`); `test_sinal_no_atalho_o_trap_mata_o_laco`, `test_fim_do_claude_para_o_laco_antes_da_limpeza` | jobs de mutação do CI no sha: pass; A1 resolvido |
| passada final que come o teto corta o fechar | `test_passada_final_que_come_o_teto_corta_o_fechar` | passou |
| atalho morto sem trap: laço sai na volta seguinte | `test_atalho_morto_sem_trap_o_laco_sai_na_volta_seguinte` | passou |
| plugin sem os marcadores da retomada não chama | `test_sem_os_marcadores_da_retomada_nao_chama` (3 casos, Projeto e Forge) | passou |
| guardas novas `jarvis:207-208`, `jarvis-forge:167-168` | M21 a M24 (`-3.json`; M17 a M20 cobrem os testes novos) | `forge-mutante --cobertura --base 228758fd`: as 4 linhas `coberta`; jobs `-3` e `-4` pass |

- Testes do delta à mão: `python3 -m unittest tests.test_jarvis_soltar`: Ran 24 tests, OK (21 s).
- Vermelho: `test_jarvis_soltar.py` do head contra `scripts/jarvis` e `scripts/jarvis-forge` de 228758fd, numa cópia em `$TMPDIR`: `test_sem_os_marcadores_da_retomada_nao_chama` falha nos 3 casos nas duas classes (6 falhas); é o único teste novo que a guarda nova distingue. Os de trap, teto e atalho morto já passavam no código anterior: descrevem guardas que existiam sem prova, e quem as prova são os mutantes M17 a M20 e M25 a M28, mortos no CI.
- Mutação: rodada local dispensada (carga); vale o CI no mesmo sha: jobs `v049-copia-apaga-atalho`, `-2`, `-3` e `-4` pass, mais as 7 specs realinhadas.

## CI do head
- run 50921948804 (head 3f38d1b1): tudo pass, fora a parte 4/10 da suíte, que caiu no teto fixo de CPU de `test_muitos_heredocs` (3,07 s contra 3,0 s), teste fora do diff e sem relação com ele; `bateria` e `teto de pulados` ficam atrás dela.
- CI do commit do parecer (4c782e9d8, diff só em docs/qa/; run 50924490281): as 10 partes da suíte pass, incluindo a 4/10 (o teto de CPU não se repetiu), teto de pulados, instalação, passos, 3.14, verificações longas e mutação pass. Só `bateria (pareceres)` falhou (17 s, o portão dos pareceres do head, que esperam os três; o push seguinte, f56d3699c, abriu run novo) e `bateria` ficou na fila atrás dele. Por isso o `- ci:` do head 3f38d1b1 vale via 4c782e9d8.
