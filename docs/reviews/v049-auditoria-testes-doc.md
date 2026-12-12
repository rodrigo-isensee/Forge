---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-testes-doc
commit: 69edc0fa00bac7d20eac0938fe4cd00cad6f6809
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1618, PR 1415, rodada 2, volta E1.1640)

Instância diferente do autor. Revalidação: o parecer anterior (d18a7598, `commit: a5e46a5c`) reprovou por A1. Delta lido: `forge-check parecer delta docs/reviews/v049-auditoria-testes-doc.md` dá `intervalo: a5e46a5c..69edc0fa`, `delta: nenhum arquivo do domínio mudou`, `revalida: sim (este parecer barrou)`. No intervalo, fora os pareceres de QA (37353ea7) e de segurança (00cbaabd), só o commit 69edc0fa muda `docs/qa/auditoria-testes-2611.md` (+17 −3), e só esse diff foi lido.

- ci: 69edc0fa00bac7d20eac0938fe4cd00cad6f6809 verde

Linha acima lida em `gh pr checks 1415` com o head em 69edc0fa: as 10 partes da suíte, a instalação, os passos, as verificações longas, o teto de pulados, a catraca e a catraca (conferência) verdes; só `bateria` e `bateria (pareceres)` vermelhas, que esperam este parecer.

## O que foi conferido no delta
- **A1 (frontmatter), resolvido:** o documento abre com o frontmatter `tipo: qa` da ADR 0004, com os mesmos campos dos outros relatórios de `docs/qa/` (por exemplo `achado-teto-doc.md` e `backlog-ate-sexta.md`); `forge-check docs --base develop` dá `docs: ok`, rc=0.
- **A2 (filtro dos 261 módulos), resolvido:** a linha 36 diz o filtro (309 entradas, 261 com arquivo `tests/test_*.py`, 48 chaves de classe que somam 1.327 s), e assim bate com a conta da rodada 1.
- **A3 (corte da janela), respondido:** a linha 32 diz que a hora do corte não foi anotada e que o número vale como ordem de grandeza. O número refeito tem um erro (A4).
- **T-9 corrigida:** agora vai ao dono como controle de segurança, com o risco escrito e a condição para tirar do CI. Os pisos citados batem com `minimo(...)` em `tests/test_hooks_parecer_pasta.py` em 0ee707eee (50, 30, 5, 36, 10), e com o piso geral de 460 em `tests/test_hooks.py:755`. A seção 4 continua só recomendando, e nenhum teste muda no diff.

## Achados
- A4 (recomendado) docs/qa/auditoria-testes-2611.md:32 · "2.500 runs" refeito em 12/12 é o teto do `total_count` da API: o próprio texto dá 1.119+711+1.130=2.960, e a mesma janela partida em 4 dá 2.960 (243+345+865+1.507). Trocar por 2.960 e tirar "causa não apurada".

## Parecer
Aprovado. A1, o único bloqueante, está resolvido, com `forge-check docs` rc=0, e A2 também. O delta só muda o relatório, e nenhum teste, hook, script ou regra entra nele (`R-DECISAO`). A4 é um número de nota de rodapé que não muda nenhuma conclusão, porque o relatório já dá a contagem como ordem de grandeza. Ele vai às ideias depois do merge, junto do A3.
