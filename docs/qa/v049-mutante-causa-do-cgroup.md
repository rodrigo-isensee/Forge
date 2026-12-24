---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-causa-do-cgroup
commit: da2510b061c0128cf19e7e22cb69c65f54ac4ab2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, PR 1692 (E1.3532), etapa E1.3566

- ci: da2510b061c0128cf19e7e22cb69c65f54ac4ab2 verde

Run 51438992279 (CI) e Catraca no `commit:`, concluídos e verdes, inclusive as 10 partes da suíte e a mutação das specs do diff.

## Parecer
Aprovado, sem achados. **Afrouxamento real: não.** Medida, piso, teto e condição de recusa são os da base; muda só o texto da CPU.

## Critério → teste → resultado
Os critérios vêm da linha da etapa E1.3532 (correção sem especificação nova).

| Critério | Teste (`tests/test_forge_mutante_teto.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| Recusa com o cgroup nomeia o cgroup | `test_cgroup_estrangulado_recusa_com_a_causa_do_cgroup` | estrangulado, no teto | passou |
| Aviso de folga com o cgroup não cita load1/nproc | `test_cgroup_sem_estrangulamento_segue_e_nao_cita_o_load` | load alto no `/proc`, sem aperto | passou |
| Aperto abaixo do teto aparece na folga | `test_estrangulado_abaixo_do_teto_segue_e_a_folga_diz_o_aperto` | cota de 1 CPU em 8 núcleos | passou |
| Sem cgroup, a causa segue load1/nproc | `test_rc3_e_carga_alta_recusa` | sem cgroup | passou |
| `memory.max` igual a `max` mede o `/proc` e diz o load | `test_cgroup_sem_limite_de_memoria_cita_o_load` | cgroup sem limite | passou |
| Recusa só por memória não cita CPU | `test_rc3_e_pouca_memoria_recusa`, `test_anon_mais_kernel_apertado_recusa_com_a_causa` | memória curta | passou |
| Origem da carga segue a condição do hook | `test_origem_da_carga_avisa_o_proc_simulado` | `/proc` real e simulado | passou |
| Não muda a medida nem o teto | grade base x head abaixo | 1728 cenários | 0 vereditos diferentes |

## Mensagens na base e no head
`teto_sem_vez` chamado nas duas árvores (base `a0e607458c2b`, head com o `bin/forge-mutante` de `da2510b061c0`), em máquina forjada por `FORGE_PROC`, `FORGE_CGROUP` e `FORGE_NPROC`. Trecho que muda ou que deveria ficar igual:

| Máquina | Base | Head | Veredito |
|---|---|---|---|
| sem cgroup, load 40 | recusa: `load1/nproc 10.00 no teto 0.75 ou acima` | igual | igual |
| sem cgroup, load 0,4 | folga: `load1/nproc 0.10 (teto 0.75)` | igual | igual |
| cgroup estrangulado, no teto | recusa: `load1/nproc 1.00 no teto 0.75 ou acima` | recusa: `CPU estrangulada no cgroup` | igual |
| cgroup sem aperto, load 40 | folga: `load1/nproc 0.00 (teto 0.75)` | folga: `CPU sem estrangulamento no cgroup` | igual |
| estrangulado abaixo do teto | folga: `load1/nproc 0.12 (teto 0.75)` | folga: `CPU estrangulada no cgroup` | igual |
| `memory.max` igual a `max`, load 40 | recusa: `load1/nproc 10.00` | igual | igual |
| estrangulado e sem memória | recusa: `load1/nproc 1.00` e memória | recusa: `CPU estrangulada no cgroup` e memória | igual |
| cgroup sem `cpu.stat` | segue: `sem medida da máquina (None)` | igual | igual |

A grade cruzou cgroup presente ou não, `memory.max` numérico, `max` ou ilegível, `cpu.stat` ausente, sem e com aperto, 4 cotas de CPU, load 0 e 40, memória do `/proc` curta e folgada, 1, 4 e 8 núcleos e anon baixo e alto: `grade: 1728 cenários, vereditos diferentes: 0`.

## Vermelho antes do verde
`bin/forge-testes --vermelho a0e607458c2ba338ab50308c56a39263dfdb5f12 --modulos test_forge_mutante_teto`. O head local era o `35da71c4eb4d`, que soma ao `commit:` só os pareceres de review e de segurança.

```
vermelho: base=a0e607458c2b head=35da71c4eb4d módulos=test_forge_mutante_teto (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-mutante-causa-do-cgroup.md, docs/reviews/v049-mutante-causa-do-cgroup.md, docs/security/v049-mutante-causa-do-cgroup.md
mantidos no HEAD: tests/mutantes/v049-mutante-causa-do-cgroup.json, tests/test_forge_mutante_teto.py
FolgaRealSemCgroupReal.test_origem_da_carga_avisa_o_proc_simulado · H=ok · B=erro · prova (API ausente)
TetoSemAVez.test_cgroup_estrangulado_recusa_com_a_causa_do_cgroup · H=ok · B=falha · prova (asserção)
TetoSemAVez.test_cgroup_sem_estrangulamento_segue_e_nao_cita_o_load · H=ok · B=falha · prova (asserção)
TetoSemAVez.test_estrangulado_abaixo_do_teto_segue_e_a_folga_diz_o_aperto · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=14; prova (API ausente)=1; prova (asserção)=3
```

Os 14 que passam na base são testes antigos ou que fixam o que não podia mudar (`memory.max` igual a `max`).

## Mutação
Os 7 mutantes de `tests/mutantes/v049-mutante-causa-do-cgroup.json` morreram no CI (job 158965188685, `mutação (specs do diff)`), o que fecha a rodada que o autor não conseguiu fazer. Do log, por guarda, sem o ID curto:

```
base=37ccf12664039b93b6c6277cdcb0329751849520 mb=37ccf12664039b93b6c6277cdcb0329751849520 rev=fd32325f154ac4b976ced6a4acc75bc638a820ff
forge-mutante: pedido=v049-mutante-causa-do-cgroup rev=fd32325f154a spec=9ec1828a8c9a7571bd7951d4502f098e1959ed89f5c0ebfee60fd80dc57a345f
morreu · bin/forge-mutante:1953 (com o cgroup, a causa é o cgroup)
morreu · bin/forge-mutante:1953 (sem o cgroup, a causa é o load)
morreu · bin/forge-mutante:1925 (memória livre legível, não a pasta do cgroup)
morreu · bin/forge-mutante:1923 (o /proc simulado chega à condição)
morreu · bin/forge-mutante:1954 (sem aperto, a folga não diz estrangulada)
morreu · bin/forge-mutante:1954 (aperto abaixo do teto aparece na folga)
morreu · bin/forge-mutante:1926 (hook sem a função de limites)
```

`bin/forge-mutante --cobertura --base a0e607458c2ba338ab50308c56a39263dfdb5f12`: as linhas de guarda mudadas (1923, 1925, 1953, 1954) saem `coberta`; a 1926 (`except`) tem mutante próprio na lista.

## Acessibilidade e permissões
`n/a`: saída de linha de comando, sem tela nem perfil de usuário.
