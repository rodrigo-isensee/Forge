---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-pesado-fila-real
commit: 26ba4d92722860d47b7acc4e49a3ddc3b027382e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v048-pesado-fila-real (E14.1527, PR 1155)

- ci: 26ba4d92722860d47b7acc4e49a3ddc3b027382e verde

## Achados
- A1 (recomendado) hooks/pesado.py:328 · `python3 -W ignore bin/forge-mutante x.json`: a opção com argumento é lida como script e o comando não pesa; só `-c` e `-m` são tratados.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| C1 mutante e suíte dirigida na fila recusam no teto (exit 2, posição) | `test_pesado_fila.FilaDeVerdade.test_mutante_na_fila_recusa_no_teto` e `test_mutante_pelo_path_tambem_recusa` | teto vencido; outra tarefa pesada continua com aviso (`test_outra_tarefa_pesada_segue_com_o_aviso`) | passou (CI; PF-M1 morreu) |
| C2 `forge-pesado status` lê a vez viva de outro clone | `test_forge_pesado`: `..._le_a_vez_viva_de_outro_clone_na_maquina`, `..._ignora_vez_vencida_da_maquina`, `..._nomeia_o_clone_pela_pasta_acima_do_git` | vez vencida; chave sob `.git` | passou (CI; PF-M2, M8, M9, M10 morreram) |
| C3 `--rodada` sem pasta da máquina gravável sai com rc 3 e a causa | `test_semaforo_rodada..._pasta_da_maquina_nao_gravavel_pula_sem_erro` | pasta da máquina não gravável; os chamadores (`forge-testes`, `forge-mutante`) ignoram o rc e a rodada segue | passou (CI; PF-M3 morreu) |
| C4 formas do PATH, `python3 [opções] script` e `bash -c` pesam; citar não pesa | `test_hooks_pesado.CasamentoPeloPath` (3 testes) | `python3 -I` sem script (sem IndexError); `forge-mutante-x`, `echo forge-mutante`, forma leve | passou (CI; PF-M4 a M7, M11, M12 morreram) |

## Cenários e resultado real
- Diff lido (hooks/pesado.py, bin/forge-pesado, testes, spec de mutantes): sem escopo fora de C1 a C4. As specs antigas (`v0451-a1b` M3, `v046-pesado-b4` B4/B6) acompanham a linha nova do casamento.
- CI do head (`gh pr checks 1155`): tudo verde no `26ba4d92` (run 47192943558, `headSha` igual); só `bateria (espera parecer)` pendente, que espera este parecer.
- Cobertura: `bin/forge-mutante --cobertura --base 0ee450e3` lista cada condição mudada com mutante declarado (bin/forge-pesado:66, 68, 70, 81; hooks/pesado.py:326, 328, 332, 383, 391, 498); a saída de C3 (`sys.exit(3)`) tem PF-M3. Nenhuma condição sem mutante.
- Mutantes, com a carga abaixo de 8 (loadavg 7,54 depois de esperar a queda): `bin/forge-mutante tests/mutantes/v048-pesado-fila-real.json`, rc=0. PF-M1 a PF-M12 todos `morreu`; PF-M11 `morreu (erro)`, o IndexError que o teste guarda.
- Vermelho antes do verde (`forge-testes --vermelho`): não rodei, pela ordem de trabalho leve; a falha de cada teste novo sai dos 12 mutantes mortos. O vermelho do autor segue com ele.
- Fora do plano de C4, sem bloqueio: opção do python com argumento (A1).
