---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-git-neutro
commit: 2fd598fe93530e614bc960ed76282456a5f3ea9e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 git neutro no forge-fechar (E14.1012)

Só o diff contra a develop (bin/forge-fechar, tests/test_fechar_git_neutro.py, ajuste em tests/test_fechar.py, specs de mutantes).

- ci: 2fd598fe93530e614bc960ed76282456a5f3ea9e verde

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

## Revalidação da volta 1 (delta 7f1034d8..7d33d981)
- Vermelho (bin/forge-testes --vermelho 7f1034d8 --modulos test_fechar_git_neutro,test_fechar): 3 provam (asserção), 122 não provam (passam na base). Provam: test_filtro_da_config_do_submodulo_nao_roda_e_o_clone_com_submodulo_fica (S1), test_uploadpack_do_promisor_do_clone_nao_roda (S2), test_textconv_da_copia_nao_roda_na_busca_da_marca. O teste de ganchos (test_commit_e_merge_do_corte_rodam_os_ganchos_da_copia) passa na base: é guarda de regressão do envio com ganchos ativos, não prova a correção.
- Mutantes (bin/forge-mutante tests/mutantes/v048-fechar-git-neutro-3.json): M10 a M15 morreram, sem sobrevivente.
- test_fechar: python3 -m unittest tests.test_fechar tests.test_fechar_git_neutro: 125 testes OK.
- CI do head (run 46620869482): suíte parte 6/10 e bateria falham em test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes; reproduzido local (falha igual).

## Revalidação da volta 2 (delta 7d33d981..2fd598fe, só specs de mutante)
- A1 resolvido: as specs v0474-mp6-disco-2 (M10, M12) e v048-limpeza-mp6 (M4, M5) têm o `de` igual à linha nova do status em bin/forge-fechar.
- Mutantes (bin/forge-mutante tests/mutantes/v0474-mp6-disco-2.json e tests/mutantes/v048-limpeza-mp6.json, --processos 4): M9 a M16 e M1 a M8 morreram, incluindo M10, M12, M4 e M5, sem sobrevivente.
- CI do head (gh pr checks 1095): suíte partes 1/10 a 10/10 (incluindo 6/10), pareceres de passos, python 3.14, verificações longas, instalação e catraca (conferência) verdes; só `bateria` e `bateria (pareceres)` ficam fora da leitura (esperam os pareceres).
