---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-forge-base-abertura
commit: 331b6768053a0dfecea6265b343f5aa6628a7539
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 (P0 da cópia leve, o jarvis-forge abre com a base certa; PR 1633)

- ci: 331b6768053a0dfecea6265b343f5aa6628a7539 verde

`gh pr checks 1633` no head: todos os checks concluídos e verdes (suíte 10 partes, teto de pulados, instalação, mutação das duas specs do diff, catraca), fora `bateria (espera parecer)`, pendente por falta deste parecer.

## Achados

## Critério → teste → resultado
Obrigações do E1.3180 (abertura atualiza a base pela forge-copia da vigente; FORGE_BASE=0 desliga; falha não impede a sessão).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Abre rodando só a forge-copia da vigente, isolada, a partir do ~/Forge | test_abertura_roda_so_a_forge_copia_da_vigente_isolada_no_forge | python3 -I, cwd | passou |
| Uma vez, fora de sessão tmux já aberta | test_com_tmux_roda_uma_vez, test_reentrada_e_sessao_aberta_nao_rodam | reentrada | passou |
| --limpar e --atualizar-vigente não rodam | test_limpar_e_atualizar_vigente_nao_rodam | modos de saída | passou |
| --dev com e sem vigente | test_dev_com_vigente_roda_a_da_vigente, test_dev_sem_vigente_avisa_e_nao_roda_nada | vigente ausente | passou |
| FORGE_BASE=0 desliga; valor inválido recusa (rc 2) | test_forge_base_0_desliga, test_forge_base_invalido_recusa_antes_de_abrir | valor fora de 0/1 | passou |
| Falha, teto (124) e registro vazio viram aviso e a sessão abre | test_falha_da_forge_copia_avisa_e_a_sessao_abre, test_teto_corta_avisa_e_a_sessao_abre, test_registro_vazio_e_dito | teto 120 s | passou |
| Registro só do dono, link recusado, não gravável avisa | test_registro_existente_e_reescrito_so_do_dono, test_registro_que_e_link_nao_e_escrito, test_registro_que_nao_se_escreve_avisa | umask 077, symlink | passou |
| forge-copia sem execução avisa | test_forge_copia_da_vigente_sem_execucao_nao_roda_e_avisa | sem bit x | passou |
| Segundos e ajuda | test_os_segundos_da_linha_sao_os_da_forge_copia, test_ajuda_mostra_a_base | n/a | passou |
| Teste de limpeza segue com cobertura | tests/test_jarvis_forge_limpeza.py (FORGE_BASE=0 no env) | isola a base sem perder casos | passou (41 testes dos dois módulos, local) |
| Mapa do forge-testes roda o módulo novo | bin/forge-testes (MAPA) | n/a | conferido no diff |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_jarvis_forge_base_abertura` saiu com `vermelho: base=e21105d013b7 head=331b6768053a`; 13 provam por asserção, 1 por exceção. Três não provam na base (test_forge_base_0_desliga, test_limpar_e_atualizar_vigente_nao_rodam, test_reentrada_e_sessao_aberta_nao_rodam): são guardas negativas ("não roda"), que passam por construção sem a função; quem as prova são os mutantes de `scripts/jarvis-forge` (guarda FORGE_BASE, sessao_aberta).
- Testes afetados no PC: `python3 -m unittest tests.test_jarvis_forge_base_abertura tests.test_jarvis_forge_limpeza`, 41 testes, OK.
- Mutação: `bin/forge-mutante --cobertura --base e21105d0...` lista todas as linhas de guarda mudadas como cobertas por mutante (nenhuma sem mutante). A rodada local foi recusada por carga (load1/nproc 1.00 acima do teto 0.75, nada executado); vale o CI da spec no mesmo head: os checks `mutação (specs do diff)` das duas specs passaram em 331b6768.
- Carga: cgroup sem `cpu.pressure` legível aqui; só testes afetados (16 s) e `--vermelho` (9 s), sem medição de velocidade ou E2E, que não se aplicam a este diff.
