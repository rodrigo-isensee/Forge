---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-testes-doc
commit: cce5760842f642a2b9f7bcc0659d0ac0ef659369
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1618, PR 1415, rodada 3, voltas E1.1651 e E1.1652)

Instância diferente do autor. Revalidação: o parecer anterior (616340ed, `commit: 69edc0fa`) aprovou. Delta lido: `forge-check parecer delta docs/reviews/v049-auditoria-testes-doc.md` dá `intervalo: 69edc0fa..cce57608`, no domínio `changelog.d/v049-auditoria-testes-doc.md` e `docs/avaliacoes/auditoria-testes-2611.md`, `revalida: sim` pelo fragmento. No intervalo, fora os pareceres de review, QA e segurança, entram 486ef357 (E1.1651) e cce57608 (E1.1652); só esse delta foi lido.

- ci: cce5760842f642a2b9f7bcc0659d0ac0ef659369 verde

Linha acima lida em `gh pr checks 1415` com o head em cce57608: as 10 partes da suíte, a instalação, os passos, as verificações longas, o teto de pulados, a catraca e a catraca (conferência) verdes; só `bateria (espera parecer)` pendente, que espera os pareceres.

## O que foi conferido no delta
- **Relatório:** `git diff -M 69edc0fa..cce57608` dá rename `docs/qa` → `docs/avaliacoes` com 98% de semelhança; a única mudança é o frontmatter `tipo: qa` trocado pela linha `versao: 0.47.16`, no formato de `docs/avaliacoes/2026-11-10-avaliacao-de-fora.md`. O corpo não mudou. Sem o frontmatter de parecer, a catraca não lê o relatório como parecer de QA, que é o motivo da volta.
- **Cadência do AQ não é afetada:** `avaliacao_pendente` (`bin/forge_governanca.py:945`) só conta arquivos com nome `<AAAA-MM-DD>*.md`; `auditoria-testes-2611.md` não casa, e `forge-check avaliacao --pendente` segue com `41 versões desde docs/avaliacoes/2026-11-10-avaliacao-de-fora.md`. O aviso ao AQ continua a sair.
- **Fragmento:** só o caminho muda para `docs/avaliacoes/auditoria-testes-2611.md`, com o mesmo tipo (`### Adicionado`) e o mesmo texto; o corpo do PR cita o caminho novo nas linhas 8 e 16. Nenhum outro arquivo cita mais `docs/qa/auditoria-testes-2611.md`, fora os pareceres.
- `forge-check docs --base develop` dá `docs: ok`. Nenhum teste, hook, script ou regra entra no delta (`R-DECISAO`).

## Achados
- A4 (recomendado) docs/avaliacoes/auditoria-testes-2611.md:20 · segue da rodada 2, só com a linha nova: "2.500 runs" refeito em 12/12 é o teto do `total_count` da API, e a soma do próprio texto dá 2.960. Vai às ideias depois do merge.

## Parecer
Aprovado. O delta só move o relatório, troca o frontmatter de parecer pela linha `versao:` da pasta e corrige o caminho no fragmento. Nenhum bloqueante.
