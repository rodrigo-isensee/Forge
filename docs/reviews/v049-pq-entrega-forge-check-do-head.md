---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pq-entrega-forge-check-do-head
commit: 4ad5d75f741578a7899a8d6d2d90ed919a97ee8f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1200, PR 1364, cartão PQ-ENTREGA-COM-FORGE-CHECK-VIGENTE), revalidação

Escopo lido: só o delta 60ed1fec..4ad5d75f pelo `forge-check parecer delta docs/reviews/v049-pq-entrega-forge-check-do-head.md` (revalida: sim; bin/forge-testes mudou depois do parecer, base origin/develop c625a89). Classe C (bin/forge-check, sensível da catraca; rótulo do dono já aplicado). O parecer anterior (E1.1189, head 5d1f0429, aprovado) segue valendo para o resto do diff.

## Achados
- A1 (recomendado) bin/forge-check:11464 · no brief de código a linha `- arquivos:` sai PREENCHER e o PQ só lê o texto da etapa; o `brief selar` (corrigir_derivados, :11707) não recalcula o prefixo. Item com o conferente só nas `- arquivos:` segue o vigente; corpo e changelog dizem que vale para os dois. Cartão: recalcular no selar.
- A2 (recomendado) bin/forge-check:12155 · `re.match(r"\s*forge-check entrega\b")` não aceita `bin/`; o PQ do head sai no conferente como "não reexecutada (comando fora da lista permitida)" em vez de "ok (é esta conferência)". Veredito igual (teste 4 fixa), mas a linha engana. Cartão: aceitar `(?:bin/)?`.

## Parecer
Aprovado. A1 e A2 vêm da rodada anterior, inalterados (bin/forge-check fora do delta).

- **Delta lido.** 4ad5d75f é merge de 60ed1fec (o parecer anterior) com c625a89e (develop, PR 1363). `git show --remerge-diff 4ad5d75f`: só bin/forge-testes, 1 arquivo, a resolução do conflito na tupla `FORGE_CHECK` (:178), que fica com as duas linhas, `test_pq_entrega_do_head` (desta branch) e `test_teto_maquina_memoria` (da develop). Nenhuma outra mudança além do merge automático.
- **Contra a develop.** `git diff c625a89e 4ad5d75f -- bin/forge-testes`: só a linha 178, com `test_pq_entrega_do_head` a mais; as entradas `test_abrir_pedido_janela` do MAPA vieram da develop sem conflito. Os três módulos existem em tests/, e `bin/forge-testes --listar bin/forge-check` traz os dois nomes da tupla.
- **Testes e mutantes.** Sem guarda nova nem mudada no delta; sem mutante novo. A suíte do head roda no CI (abaixo).
- **CI.** `gh pr checks 1364` no head 4ad5d75f (run 48342890125, headSha 4ad5d75f, completed success): tudo verde, fora `bateria (espera parecer)` pendente, que espera este parecer.
- ci: 4ad5d75f741578a7899a8d6d2d90ed919a97ee8f verde
