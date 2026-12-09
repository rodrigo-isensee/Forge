---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pq-entrega-forge-check-do-head
commit: 4ad5d75f741578a7899a8d6d2d90ed919a97ee8f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (PQ-ENTREGA-COM-FORGE-CHECK-VIGENTE; E1.1202, PR 1364), revalidação por delta

- ci: 4ad5d75f741578a7899a8d6d2d90ed919a97ee8f verde

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`, texto do PQ do autor no `brief gerar` de código e no `--volta`), classe C.

## Delta lido
`forge-check parecer delta` do parecer anterior (commit `5d1f0429`, aprovado sem achados, E1.1191) mostra um só arquivo do domínio, sem contar o que veio da develop: `bin/forge-testes`. O delta é o merge `4ad5d75f` (pais `60ed1fec` e develop `c625a89e`); `60ed1fec` sobre `5d1f0429` só traz pareceres em `docs/`.
- **Nada além do conflito.** O patch da branch sobre a base, antes (`c6f8567d..60ed1fec`) e depois do merge (`c625a89e..4ad5d75f`), é idêntico salvo uma linha: a tupla `FORGE_CHECK` de `bin/forge-testes:178`, que fica com as duas entradas (`test_pq_entrega_do_head` da branch e `test_teto_maquina_memoria` da develop). As entradas `test_abrir_pedido_janela` (`bin/forge-testes:217` e `bin/forge-testes:262`) vêm da develop (presentes em `c625a89e`). `bin/forge-check` e os testes do pedido não mudam.
- **Efeito de segurança: nenhum.** A tupla só escolhe quais testes rodam quando `bin/forge-check` muda; a resolução amplia a seleção (nenhum teste sai), sem alterar portão, isenção nem texto executado.
- **CI no Revisar-sha.** Check-runs de `4ad5d75f`: suíte 1/10 a 10/10, bateria (passos, verificações longas, python 3.14, suíte verde), instalação, teto de pulados, árvore já provada, catraca e catraca (conferência) concluídos com sucesso; os de push na develop, pulados. Sem mutante novo (o delta não toca código de controle).
- **PA-7.** Nenhum item AR é tocado pelo delta (sem interpretador, `cd`, `gh api`, pasta do git nem guarda de hook).

Achados anteriores: nenhum.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do delta e comparação dos patches; varreduras de segredo e de dependências não se aplicam (o delta não traz segredo, dependência nem workflow).
