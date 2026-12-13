---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-uso-da-cota
commit: 3552beee9d7db309fe51bf252b1cdcb2b8fb2ccf
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 (uso da cota de CPU do cgroup, PR 1436)

Etapa E1.1862, head 3552beee, base e71f1022. Primeira rodada. Depois de 3552beee só entrou o commit de parecer do review (27e4810b, só `docs/reviews/`).

- ci: 3552beee9d7db309fe51bf252b1cdcb2b8fb2ccf verde

Contagem por severidade: 0 críticos, 0 altos, 0 médios, 0 baixos.

## Achados

## Critério → teste → resultado
O pedido é de função pura sem chamador (`uso_da_cota_de_cpu`); as obrigações vêm do pedido e do desenho `docs/arquitetura/mutante-carga-e-vez.md` (S2, S3, S4, X10), não de `CA-n` de UX.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S2: `cpu.max` ausente, "max", malformado, não positivo dá `None` | `test_sem_cpu_max_da_none`, `test_cota_max_malformada_ou_nao_positiva_da_none`, `test_limites_sem_cota_da_nucleos_none` | vazio, zero, negativo | passou |
| S3: `usage_usec` ausente, não inteiro, negativo ou que volta dá `None` | `test_usage_ausente_na_primeira/segunda_leitura_da_none`, `test_usage_nao_inteiro_da_none`, `test_usage_negativo_da_none`, `test_contador_que_volta_da_none`, `test_sem_cpu_stat_da_none`, `test_cpu_stat_ilegivel_da_none` | ausente, negativo, regressão do contador | passou |
| S4: relógio parado ou voltando dá `None` | `test_relogio_parado_da_none`, `test_relogio_voltando_da_none` | t1 == t0, t1 < t0 | passou |
| X10: denominador `min(cota/período, afinidade)`, cota fracionária sem arredondar | `test_meia_cota_de_duas_cpus_da_meio`, `test_cota_fracionaria_nao_arredonda`, `test_afinidade_maior_que_a_cota_nao_muda_a_conta`, `test_cpuset_de_dois_nucleos_com_cota_de_quatro_cheio_da_um` | cota menor e maior que a afinidade, fração | passou |
| Janela fixa de 3 s com espera real | `test_janela_padrao_e_de_tres_segundos_e_espera_de_verdade` | `n/a` | passou |
| Raiz do cgroup: explícita, `FORGE_CGROUP`, sistema | `test_raiz_explicita_vale_sobre_o_forge_cgroup`, `test_sem_raiz_le_o_forge_cgroup`, `test_sem_raiz_nem_forge_cgroup_le_o_cgroup_do_sistema`, `test_sem_afinidade_injetada_le_a_do_processo` | precedência | passou |
| Refatoração de `limites_do_cgroup` sem mudar o resultado | `test_limites_sem_cota_da_nucleos_none`, `test_linha_com_outro_formato_no_cpu_stat_nao_tira_a_medida` e a suíte existente do CI | `n/a` | passou |

## Provas
- CI do head: check-runs de 3552beee lidos por `gh api .../commits/3552beee.../check-runs`: suíte python 3.12 partes 1 a 10, `bateria (passos)`, `bateria (pareceres)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `bateria (suíte verde, falta parecer)`, `catraca`, `catraca (conferência)`, `instalação (python 3.14)`, `teto de pulados`, `árvore já provada na develop`: todos `success`; o resto `skipped`.
- Vermelho antes do verde (`bin/forge-testes --vermelho e71f1022... --modulos tests.test_mutante_uso_da_cota`, rodado por mim): `contagem: não prova (passa na base)=1; prova (API ausente)=21`. O único que passa na base é `test_limites_sem_cota_da_nucleos_none`, teste de regressão da refatoração de `limites_do_cgroup` (comportamento que já existia), esperado. Os outros 21 caem na base e passam no head.
- Mutação: `bin/forge-mutante` nas três specs (`v049-mutante-uso-da-cota.json`, `-2.json`, `-3.json`), rc=0, 22 mutantes (UDC-M1 a UDC-M22), todos `morreu`, nenhum sobrevivente, nenhum sem veredito.
- Cobertura de guarda: `bin/forge-mutante --cobertura --base e71f1022...` lista só linhas `coberta`, nenhuma condição mudada sem mutante.
- Janela de carga (rodada do mutante): `load1/nproc 0.00` (teto 0.75), 10,1 GB livres; a primeira tentativa foi recusada por carga 1.00 e repetida quando baixou. A rodada não é de velocidade nem E2E; a carga fica registrada por transparência.
- Sem linha de suíte local, por decisão do dono de 13/12: a prova completa é o CI.
- Acessibilidade e E2E: não se aplicam (sem tela nem fluxo; função sem chamador).
- Oráculo: o pedido não é de guarda com gatilho de oráculo; sem `oraculo:`.
