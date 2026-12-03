---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-piso-pelo-cgroup
commit: 2d7944155e9b139602f8be6473acf426b34b2063
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: piso de memória e núcleos pelo cgroup (E14.1488)

- ci: 2d7944155e9b139602f8be6473acf426b34b2063 verde

Diff testado: `bin/forge_apoio_testes.py`, `hooks/agentes.py`, `scripts/suite-paralela.py`, `tests/test_piso_cgroup.py`, spec de mutantes. O PR tem 6 arquivos e é de classe C.

## Critério → teste → resultado
| Obrigação (E14.1478) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Livre do container vale quando menor que o do nó; trava no piso | test_livre_do_container_vale_quando_menor_que_a_do_no | 1 GiB livre contra piso de 2 GB | passou |
| Cache inativo não conta como uso | test_cache_de_arquivo_inativo_nao_conta_como_uso | desconto de inactive_file | passou |
| Sem limite (`max`), lixo ou arquivo ausente cai no nó | test_sem_limite_ou_ilegivel_cai_no_no | os três casos | passou |
| cpu.max limita os núcleos; `max` não | test_cpu_max_limita_os_nucleos_e_max_nao | 4 contra 12 | passou |
| /proc simulado não lê o cgroup real | test_proc_simulado_ignora_o_cgroup_real, test_medir_com_proc_simulado_pede_cgroup_simulado | isolamento de teste | passou |
| memory.stat com linha de 3 colunas | test_linha_extra_no_memory_stat_nao_derruba_o_limite | linha malformada | passou |
| suite-paralela lê memória e núcleos do container | SuiteParalelaPeloCgroup (2 testes) | sem núcleos do nó (None), sem limite | passou |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_piso_cgroup`): base=800ed5e4c931 head=2d7944155e9b, 8 provam (4 por asserção, 4 por API ausente) e 1 não prova.
O que não prova é `test_sem_limite_ou_ilegivel_cai_no_no`: passa na base porque é teste de reserva (sem limite, o resultado é o do nó, igual ao da base). Os mutantes M10 e M13 o protegem, então não bloqueia.

Mutantes (`bin/forge-mutante tests/mutantes/v048-piso-pelo-cgroup.json`): M1 a M13 todos "morreu", nenhum sobrevivente (M10, M12 e M13 morrem por erro do teste, com o controle verde). `--cobertura --base 800ed5e4`: todas as linhas de guarda mudadas estão cobertas, nenhuma sem mutante (`base=800ed5e4c931 mb=800ed5e4c931 rev=2d7944155e9b`).

Sondagem fora do plano: `cpu.max` com período 0 levanta ZeroDivisionError em `limites_do_cgroup`. O kernel não aceita período abaixo de 1 ms, então não é alcançável e não gera achado.
