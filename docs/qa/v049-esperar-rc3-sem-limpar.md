---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-rc3-sem-limpar
commit: 2b1f62e13e57a59acee9b2871b27f390118bf2cd
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 esperar-rc3-sem-limpar (PR 1287)

- ci: 2b1f62e13e57a59acee9b2871b27f390118bf2cd verde

CI do PR 1287 no head: `gh pr checks 1287` com tudo `pass` (suíte partes 1 a 10, pareceres, passos, python 3.14, instalação, catraca, teto de pulados); fora isso, só `bateria (espera parecer)` pendente, que espera este parecer, e `skipping` das tarefas de push na develop. O run é do sha 2b1f62e1.

Escopo (E1.774): o embrulho do envio longo passa a `<envio> > <log> 2>&1; echo "rc=$?" >> <log>`, em `skills/esperar-estado/SKILL.md` e `envio-longo.md`; o 3 do `forge-fechar --sem-limpar` aparece como `fim=rc=3`, não mais `rc=1`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Saída 3 do envio aparece como `fim=rc=3` | `LacoDoLog.test_envio_com_saida_3_mostra_rc_3` | código diferente de 0 e 1 | passou; cai na base |
| Nenhum embrulho com `rc=1` fixo (skill e detalhe) | `LacoDoLog.test_embrulhos_gravam_o_codigo_real` | exatamente 2 embrulhos (guarda de suíte vazia) | passou; cai na base |
| Falha comum segue `fim=rc=1` | `LacoDoLog.test_envio_que_falha_sai_e_mostra_rc_1` | rc=1 real | passou |
| Descrição do `$?` sem aspas na skill | `test_forge.TmpdirComRecuo` | texto de conformidade | passou |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho 0577bd10 --modulos tests.test_esperar_estado`, `FORGE_SUITE_PROCS=1`): 2 provam (asserção), 18 passam na base (preexistentes); nenhum cai no head.

```
tests.test_esperar_estado.LacoDoLog.test_embrulhos_gravam_o_codigo_real · H=ok · B=falha · prova (asserção)
tests.test_esperar_estado.LacoDoLog.test_envio_com_saida_3_mostra_rc_3 · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=18; prova (asserção)=2
```

Mutação: `bin/forge-mutante tests/mutantes/pn5-espera-envio.json` recusou pela carga (load1/nproc 1.00 acima de 0,75; nada executado). Mutante M2 (o `echo "rc=` com o código real trocado por `rc=1` fixo) aplicado à mão na cópia: `LacoDoLog` falhou (3 falhas em 6), ou seja, morreu; árvore restaurada. O diff muda uma linha de guarda e a spec traz um mutante para ela.

À mão no head: `python3 -m unittest tests.test_esperar_estado` (20 testes, OK) e `tests.test_forge.TmpdirComRecuo` (2 testes, OK). `grep "echo rc=1"` em `skills/esperar-estado/`: 0 ocorrências.
