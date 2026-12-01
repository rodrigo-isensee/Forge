---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-git-neutro
commit: 7f1034d8e90a8ff446dd55b2f2a462eba3e0ce2e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 git neutro no forge-fechar (E14.1012)

Só o diff contra a develop (bin/forge-fechar, tests/test_fechar_git_neutro.py, ajuste em tests/test_fechar.py, specs de mutantes).

- ci: 7f1034d8e90a8ff446dd55b2f2a462eba3e0ce2e verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Leitura sem gancho nem fsmonitor; envio com pre-push ativo (R-VERIFY) | test_pre_push_roda_no_envio_e_leitura_sem_gancho_nem_fsmonitor | gancho no envio x leitura | passou; falha na base |
| Driver de merge da cópia não roda | test_driver_de_merge_da_copia_nao_roda_no_merge_tree | filtro/driver na config da cópia | passou; falha na base |
| Config ilegível: git não roda (128) | test_config_ilegivel_na_leitura_dos_filtros_o_git_nao_roda | config ilegível | passou; falha na base |
| GIT_CONFIG_COUNT fora da forma não é avaliado | test_contador_herdado_fora_da_forma_nao_e_avaliado | injeção por aritmética | passou; falha na base |
| Contador herdado válido é mantido e vale no envio | test_contador_herdado_valido_fica_e_vale_no_envio | contador herdado | passou; passa na base (guarda de regressão) |

## Cenários e resultado real
- Vermelho (`bin/forge-testes --vermelho 139e8663e17e --modulos test_fechar_git_neutro`): base=139e8663e17e head=7f1034d8e90a; 4 provam (asserção), 1 não prova (passa na base, é guarda de regressão do comportamento herdado).
- Mutantes (`bin/forge-mutante` das duas specs, `--processos 3`): M1 a M9 morreram (M4 morreu por erro do teste sob o mutante com o controle verde). Sem sobrevivente.
- Existentes: `python3 -m unittest test_fechar test_fechar_git_neutro` em tests/: 121 testes OK.
- CI do head: `gh pr checks 1095` com suíte 1/5 a 5/5, pareceres, passos, python 3.14, instalação e catraca verdes; só `bateria (espera parecer)` pendente, como esperado.
