---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-prepush-rc3
commit: 8dc90a5b739d5fe7c774170ed61c973d116389ff
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (PR 1218, E1.516)

- ci: 8dc90a5b739d5fe7c774170ed61c973d116389ff verde
Check-runs do commit lidos com `gh api .../commits/8dc90a5b/check-runs`: bateria (suíte verde, falta parecer), bateria (pareceres), bateria (passos), bateria (python 3.14), bateria (verificações longas), catraca (conferência), catraca (conferência verde, falta rótulo), as 10 partes da suíte e teto de pulados, todos `success`. Os dois commits seguintes na branch (a51ea286, e042d74d) só acrescentam pareceres de review e segurança.

## Escopo
Diff do PR contra a base: a classe `EsperaDoRotulo` em `tests/test_pre_push_afetados.py`, a spec `tests/mutantes/v049-prepush-rc3.json` (M1 a M4), o fragmento do changelog e o trecho do dono em `.githooks/pre-push` (commit 8dc90a5b): no plano dirigido, a saída 3 do `forge-testes` é espera do rótulo, não falha. Obrigação: PREPUSH-RC3-COMO-FALHA (R-CONFORMIDADE: o rótulo é decisão do dono).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| rc 3 no dirigido é espera: sai 3, sem `causa=` nem "falharam", sem `.dirigida` | T1 `test_t1_rc3_dirigido_e_espera_...` | o rc 3 exato; a prova não é anotada | passou no head, cai na base |
| outro rc (1) no dirigido segue falha com `causa=testes` | T2 | rc logo fora de 3 | passou |
| rc 3 fora do dirigido (suíte inteira) segue falha | T3 | plano completo | passou |
| espera não vale com nada a rodar (`nada=1`) | M4 (equivalente declarado) | `nada` | ver abaixo |

## Vermelho antes do verde
Comando: `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho origin/develop --modulos test_pre_push_afetados`
```
vermelho: base=181afe19ccf3 head=8dc90a5b739d módulos=test_pre_push_afetados (restrito por --modulos)
...EsperaDoRotulo.test_t1_rc3_dirigido_e_espera_sai_3_sem_falharam_nem_causa_nem_prova · H=ok · B=falha · prova (asserção)
...EsperaDoRotulo.test_t2_controle_rc1_dirigido_segue_falha_com_causa_testes · H=ok · B=ok · não prova (passa na base)
...EsperaDoRotulo.test_t3_controle_rc3_fora_do_dirigido_segue_falha · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=38; prova (asserção)=1
```
T1 cai na base e passa no head, como deve. T2 e T3 são controles que passam dos dois lados por desenho (guardam que o trecho não alarga a espera). Rodada local da classe: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_pre_push_afetados.EsperaDoRotulo`, 3 testes, OK.

## Bordas
- rc 1 no dirigido e rc 3 no completo (T2, T3) cobrem os dois lados da condição `rc == 3 && completa == 0`.
- Mutantes: a spec traz 4 entradas para 3 linhas de guarda do trecho (rc 3, plano dirigido, `nada`); M1 a M3 apontam um teste cada que cai (M1 só T1; M2 só T2; M3 só T3, pelos nomes na spec). M4 é declarado equivalente com justificativa plausível (com `nada=1` a suíte é `true`, rc 0). O brief proibiu rodar mutante nesta máquina: a spec não foi executada aqui, e a mutação fica para o CI e para a rodada por versão. A conferência foi da spec contra o diff: não há linha de guarda sem mutante.
- Fragmento do changelog presente, no formato `### Corrigido`.
