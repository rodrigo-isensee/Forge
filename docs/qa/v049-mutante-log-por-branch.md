---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-log-por-branch
commit: 60d440c9c031cba3e71abc4c1f37d3fc7394f8c9
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049 (PR 1277, MUTANTE-LOG-SOBRESCRITO-ENTRE-AGENTES, E1.688; revalidação E1.724, volta 1)

- ci: 60d440c9c031cba3e71abc4c1f37d3fc7394f8c9 verde

Revalidação só do delta `f0ce5636..60d440c9` (`bin/forge-mutante`, os testes da sonda S1, A2 e A3, a spec `-2`, o M4 mudado). O parecer anterior (head `b7627aab`, aprovado, 7d93eb58) fica como julgado; este vale para o head `60d440c9`. O head remoto `fb4d97f6` só soma o parecer de segurança.

CI: check-runs de `60d440c9` (API `commits/<sha>/check-runs`): as 10 partes da suíte, `bateria (passos)`, `(python 3.14)`, `(verificações longas)`, `(pareceres)`, `teto de pulados`, `instalação`, `catraca`, `catraca (conferência)` e `árvore já provada na develop` em `success`; os `skipped` são de push na develop. Nenhum pendente nem vermelho.

## Achados

- A1 (recomendado) bin/forge-mutante:1040 · log da mesma branch com 1 linha (truncado após `head=`) ainda recusa toda rodada seguinte ("não é da branch") sem dizer que basta apagar o arquivo; o log vazio agora regrava (melhorou); falta mensagem e teste. Segue como cartão.

## Critério → teste → resultado
Obrigação do delta: a rodada parcial e a dirigida deixam a prova no log (S1, A2) e a gravação não trunca o log de outra branch (A3).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `--ids` com `--log` grava `só os ids:` e o `forge-check` recusa a rodada parcial (S1) | `test_ids_com_log_deixa_a_rodada_parcial_no_log_e_a_entrega_recusa` | spec com 2 mutantes, 1 escolhido; motivo exato do `motivo_da_prova` | passou; na base f0ce5636 cai (asserção) |
| `--base` com `--log` grava `base= mb= rev=` na 3.ª linha (A2) | `test_base_com_log_deixa_a_rodada_dirigida_no_log` | commit mudado depois da base; 3 primeiras linhas do log | passou; na base cai (asserção) |
| A gravação reconfere a 2.ª linha no fd e não trunca o log de outra branch criado depois da conferência (A3) | `test_gravar_o_log_reconfere_a_branch_e_nao_trunca_o_log_de_outra_criado_depois_da_conferencia` | log de outra branch byte a byte igual; nada executado | passou; na base erro (assinatura nova de `com_log`) |
| O atalho simbólico criado depois da conferência não é seguido (reescrito para o `com_log` novo) | `test_gravar_o_log_nao_segue_link_simbolico_criado_depois_da_conferencia` | alvo vazio, para a reconferência não mascarar o `O_NOFOLLOW` | passou; na base erro (assinatura) |

Os demais testes do módulo (log distinto por item, nome sanitizado, HEAD sem branch, atalho na leitura, `--log` sem SPEC, sem `--log`) não mudaram de regra e passam na base: controles, não provas do delta.

## Cenários e resultado real

Vermelho antes do verde (`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho f0ce563699c12e7740da92e4a5db5d7606360c5d --modulos test_forge_mutante_log_branch`, saída 0; a cópia do QA está em `fb4d97f6`, que difere de `60d440c9` só no parecer de segurança):
```
vermelho: base=f0ce563699c1 head=fb4d97f6481d módulos=test_forge_mutante_log_branch (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-mutante-log-por-branch.md, docs/security/v049-mutante-log-por-branch.md
mantidos no HEAD: tests/mutantes/v049-mutante-log-por-branch-2.json, tests/mutantes/v049-mutante-log-por-branch.json, tests/test_forge_mutante_log_branch.py
test_base_com_log_deixa_a_rodada_dirigida_no_log · H=ok · B=falha · prova (asserção)
test_gravar_o_log_nao_segue_link_simbolico_criado_depois_da_conferencia · H=ok · B=erro · prova (exceção)
test_gravar_o_log_reconfere_a_branch_e_nao_trunca_o_log_de_outra_criado_depois_da_conferencia · H=ok · B=erro · prova (exceção)
test_ids_com_log_deixa_a_rodada_parcial_no_log_e_a_entrega_recusa · H=ok · B=falha · prova (asserção)
(seis testes antigos: H=ok · B=ok · não prova (passa na base))
contagem: não prova (passa na base)=6; prova (asserção)=2; prova (exceção)=2
```
Nenhum teste cai no HEAD; os quatro do delta provam.

Mutantes (`FORGE_SUITE_PROCS=1 bin/forge-mutante tests/mutantes/v049-mutante-log-por-branch-2.json --processos 1`, depois `bin/forge-mutante tests/mutantes/v049-mutante-log-por-branch.json --ids M4 --processos 1`, ambos rc=0, rev=`fb4d97f6481d`):
```
M9 · morreu · bin/forge-mutante:1040
M10 · morreu · bin/forge-mutante:1496
M11 · morreu · bin/forge-mutante:1529
só os ids: M4
M4 · morreu · bin/forge-mutante:1033
```
Lista contra o diff: a reconferência `texto and texto.splitlines()[1:2] != ...` = M9; `Eco(...) if args.log` (`--ids` e `--base` no log) = M10; o preâmbulo passado a `com_log` = M11; `O_RDWR | O_CREAT | O_NOFOLLOW` (linha mudada da gravação) = M4. O `if args.base` e o `if args.ids is not None` não mudaram; as trocas de `redirect_stdout` não são condição. Nenhuma guarda mudada sem mutante.

Testes que o diff alcança: o módulo `test_forge_mutante_log_branch` (11 casos) rodou no vermelho (verde no head); o resto da suíte é do CI do head (verde).

Fora do delta: a sonda S2 da segurança (`forge-check entrega` aceita rodada dirigida por `--base` intermediário) é do cartão ENTREGA-ACEITA-RODADA-DIRIGIDA, não deste pedido.
