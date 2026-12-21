---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-atalho
commit: 228758fd95e4c2fadcb532f0e962dd7e4d4d0d3b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 (PR 1642, atalhos jarvis e jarvis-forge soltam as cópias entregues, E1.3255)

1ª rodada, head 228758fd (Base-sha 7c1ae84b). Escopo: o diff contra a base, em `scripts/jarvis`, `scripts/jarvis-forge`, `bin/forge-testes` (mapa), `tests/test_jarvis_soltar.py` (novo, 14 testes), `tests/test_jarvis_limpa_wt.py` e as specs de `tests/mutantes/` (2 novas e 7 realinhadas ao texto novo). Obrigações: o texto do fragmento `changelog.d/v049-copia-apaga-atalho.md` e as guardas do corte A3 do COPIA-APAGA-AO-ENVIAR.

- ci: 228758fd95e4c2fadcb532f0e962dd7e4d4d0d3b verde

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

## Achados
- A1 (recomendado) scripts/jarvis-forge:498 · a cobertura lista `trap parar_soltar EXIT` (461) e a chamada `parar_soltar` (498) sem mutante; só a remoção dos dois juntos derruba o teste. Declare um mutante para cada um e vire cartão depois do merge.
