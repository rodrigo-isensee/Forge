---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-log-check-falsos-aspas
commit: 76c8b27c6a4a88cb407ed0f5430932f3d29d2590
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (LOG-CHECK-FALSOS-ASPAS, PR 1471)

Etapa E1.2084, brief v049-tech-lead-1102, head 76c8b27c, base d0bece24. Primeira rodada, lista completa. A etapa do autor é E1.2080, que trata os A2 e A3 do parecer de `melhoria/v049-log-check-mktemp-aspas` (E1.2069).

- ci: 76c8b27c6a4a88cb407ed0f5430932f3d29d2590 verde

## Parecer
Aprovado. O diff tem um commit (`test(fechar): ...`, Conventional Commits) com `tests/test_fechar_log_check.py` e o fragmento `changelog.d/v049-log-check-falsos-aspas.md`. O falso `chmod` (linha 105) e o falso `check-lento` (linha 165) passam os caminhos por `shlex.quote`, como o PR 1469 fez no `mktemp`. O registro do chmod ganha espaço no nome. O alvo do check-lento é uma cópia do `check` numa pasta com espaço, e não num nome com espaço: assim, `exec .../check com espaço` sem aspas não roda o check original por acaso. Com isso, o teste fica vermelho sem as aspas em qualquer TMPDIR. O PR faz o que o E1.2080 pede, nem mais nem menos. `bin/forge-fechar` não muda: 0 linhas de código no H1.

- Teste: no head, rodei só o módulo afetado, `tests.test_fechar_log_check`: 12 testes OK.
- Mutante à mão (o `bin/forge-mutante` recusa arquivo de teste, M1): apliquei cada um na cópia de revisão com Python, rodei o módulo inteiro e restaurei a árvore. M1 tira o `shlex.quote` do registro na linha 105: morre com ERROR em `test_o_chmod_da_pasta_do_log_age_sobre_a_pasta_ja_aberta_e_nao_sobre_o_caminho`. M2 tira o `shlex.quote` do alvo na linha 165: morre com FAIL em `test_fechamento_grava_uma_linha_subida_por_passo_e_a_do_6_com_merged`. Isso bate com o que o PR descreve.
- Guardas: o diff não muda nenhuma linha de guarda de código de controle. Por isso, não há declaração em `tests/mutantes/`, e os dois mutantes acima cobrem as duas trocas.
- Falso de comando (item 12 do checklist): o falso segue com o nome exato `chmod` e repassa `"$@"` ao `/bin/chmod`. O check-lento roda uma cópia fiel do `check` (`shutil.copy2`) e o único chamador é o teste das linhas `subida:`. Nenhum falso fica mais frouxo que o script.
- Regras de leitura do `praticas.md` que alcançam o diff (nomes, duplicação, regras com ID): nada a apontar. O fragmento do changelog está presente. Nada de projeto de origem entra (R-NEUTRO), nada tem custo (R-CUSTO) e nada afrouxa regra. O PR segue em rascunho até os 3 pareceres (R-REVIEW). Pela classe C, `forge-check pr` pede também QA e segurança.
- Suíte: o CI do head 76c8b27c está verde (run 49236508049); só falta `bateria (espera parecer)`, que espera os pareceres. Não rerrodei a suíte.
