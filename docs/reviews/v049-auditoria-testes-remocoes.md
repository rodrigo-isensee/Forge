---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-testes-remocoes
commit: 62e4d937986da8485e3a71563eec624df52bed98
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049 (E1.2557, PR 1561, auditoria dos testes: juntar, tirar ou manter, classe T)

Terceira rodada (revalidação H3), só o delta desde o parecer aprovado em `67cccf15`.

- delta lido: `forge-check parecer delta docs/reviews/v049-auditoria-testes-remocoes.md`, intervalo `67cccf15..62e4d937`; no domínio, só `docs/avaliacoes/auditoria-testes-2611-remocoes.md` (linhas 43 e 49, T-2 e T-8, A1 e A2 do QA aplicados). O parecer do QA (`docs/qa/`) fica fora do domínio.
- T-2 confere: `tests/config.json:716` guarda "se esse custo fica maior ou menor que o das outras opções" de `R-DECISAO.md`; das 4 frases de `tests/test_pergunta_maior_menor.py`, só as 3 da skill `modo-iniciante` perdem guarda. A pergunta ao dono diz isso.
- T-8 confere: `CoberturaDaCatraca` existe em `tests/test_pre_push_patch.py:166` (6 testes); a condição acrescentada (só sai se o dono descartar o PP1) é a mesma da proposta, sem mudar a recomendação.
- Sem achado novo; o resto do documento não mudou.

## Parecer
Aprovado.

- ci: 62e4d937986da8485e3a71563eec624df52bed98 verde
`gh pr checks 1561` no head: suíte 10/10, teto de pulados, instalação, mutação (lista e diff), catraca (conferência) e bateria (passos, python 3.14, verificações longas, pareceres) verdes.
