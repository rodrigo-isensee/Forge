---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-revalidacao
commit: 76d5ccb6eca8122a22360943594fc537c71ba2a6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1267, ENTREGA-REVALIDACAO-HEAD-DE-PARECER, E1.632, revisão E1.644)

Gatilhos: controle do Forge (conferência da entrega em `bin/forge-check`), parecer de portão como prova.

- ci: 76d5ccb6eca8122a22360943594fc537c71ba2a6 verde

CI do head (`gh pr checks 1267`, run 47583170628 e 47583170602): suíte 3.12 partes 1/10 a 10/10, bateria (passos, pareceres, verificações longas, 3.14, suíte verde), instalação 3.14 (ponta a ponta), catraca (conferência), teto de pulados e árvore já provada em `pass`. Pendentes só `bateria (espera parecer)`, que espera este parecer, e `catraca (espera rótulo)`, que espera o rótulo `afrouxa-regra` do dono (decisão do dono das 19:59). Esse pendente não reprova (brief E1.644). A mutação roda no CI.

Lido: o diff inteiro de `3f49d844..76d5ccb6` (3 commits). Os testes e os mutantes foram lidos para conferir as guardas. Rodado aqui: só `tests.test_entrega_ancestral_pareceres` (26 testes, OK) e as sondas abaixo, sobre as fixtures dele.

## O que a mudança abre e o que segura
1. Entrega do portão (`bin/forge-check:3948`, `12097`): o `Revisar-sha:` X vira o Desde também com código depois de X. O código do autor até X sai do escopo do portão; o código depois de X segue no escopo e reprova como fora do declarado (`test_codigo_depois_de_x_segue_no_escopo_do_portao`). X vem do cabeçalho do brief selado (registro do Jarvis, regex sha40). O X que não é ancestral do head não vira Desde (`test_revisar_sha_fora_da_branch_nao_vira_desde`, mutante R3), e o igual ao head também não (R1). O X atrás da conferida também não, e a volta conferida não volta ao escopo do portão (`test_revalidacao_com_revisar_sha_antigo_conta_da_conferida`, R2). O X na base cai no `veredito_do_desde` (`--desde sem conferência anterior`, falha fechada). O `pedido_na_entrega` continua valendo em `X..head`.
2. Entrega do código (`bin/forge-check:3955-3968`, `4224`): o parecer ancorado sobre X segue isento do M2 com a volta do autor em cima. Isso vale só se todo commit que o muda em `X..head` está na leva só de parecer logo depois de X, e se antes de X ele mudou só em commit só da pasta do tipo, nunca no próprio X. Os ataques do brief:
   - Reprovado trocado pelo autor depois da volta: fora (`test_ataque_reprovado_trocado_pelo_autor_depois_da_volta`).
   - Reprovado apagado: escondido, reprova (`test_ataque_reprovado_apagado_pelo_autor_na_volta`).
   - Parecer sem brief selado do papel: não é ancorado, fica fora (`test_ataque_parecer_sem_brief_selado_do_papel`).
   - Parecer do papel autor da volta: a guarda E50.6/E1.568 A1 se mantém (`test_ataque_parecer_do_papel_autor_com_a_volta`).
   - Código disfarçado no commit do parecer (`test_ataque_codigo_disfarcado_no_commit_do_parecer`, R5) e parecer gravado pelo autor com código antes de X (`test_ataque_parecer_gravado_pelo_autor_antes_de_x_junto_do_codigo`, R6): fora.
3. Endurecimento: `bin/forge-check:3962` só leva ao git um `commit:` sha40. Antes, o texto do frontmatter chegava ao `merge-base --is-ancestor` sem checagem de forma. A sonda S2 confirma que `commit: --output=...` fica fora.

Sondas extras (não provam bloqueante; registro do que foi tentado):
- S1: o portão grava o reprovado e o autor sobe a volta. Depois, num ramo lateral a partir de X, o autor troca o texto do parecer com o mesmo veredito e mescla o ramo depois da volta. O merge não fica como commit que muda o parecer no `--full-history`, e cada commit lateral passa sozinho no `so_pareceres_depois`. Esperado: fora. Obtido: rc 1, com `fora (merge de ... não conferido)`, `o merge ... traz "docs/security/x.md" fora dos pareceres conferidos` e `fora (parecer não conferido ou superado)`. O `merges_nao_conferidos` fecha esse caminho.
- S2: `commit: --output=/tmp/x` no parecer. Esperado: nenhum argumento do autor chega ao git e o parecer fica fora. Obtido: rc 1, fora.

Residual sem mudança: o parecer forjado por um autor de outro papel, num commit só de parecer logo depois de X, é o caso aceito do E50.1. O hook `conformidade` dá a pasta só ao papel do portão, e o `forge-check pr` exige o parecer sobre o head ou a revalidação por delta. Com a volta em cima, o `commit: X` desse parecer fica velho para o `pr`, que não o aceita como aprovação do head.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, o teste afetado e as sondas locais sobre as fixtures do teste. Sem gitleaks nem varredura de dependências: o diff não traz segredo nem dependência nova.
