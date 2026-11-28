---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v0481-ambiente-claude-path
commit: 310fdb29b6f82d875c5a04d10384716fd6350c2c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (E14.18, PR #965, voltas 2 e 3, delta 75f2e456..310fdb29)

Revalidação. Li só `forge-check parecer delta docs/reviews/v0481-ambiente-claude-path.md`: intervalo 75f2e456..310fdb29, no domínio só `tests/mutantes/v0480-ambiente-recriacao.json` (M7, M12, M16) e `tests/test_reval_delta.py` (1 linha).

## Delta lido
- A1 da rodada anterior resolvido: M7 e M12 trazem no `de` a regex nova da scripts/preparar-estacao.sh:198, e M16 ancora no comentário `# DEVCONTAINER-CLAUDE-NO-PATH` da linha 195, logo abaixo do `[ "$simular" = 0 ] || return 0` (194). As guardas e os testes de cada mutante não mudam; só o texto de busca acompanha a fonte.
- A2 da rodada anterior resolvido: tests/test_reval_delta.py:147 passa a contar 2 linhas de tests/test_guia_varios_projetos.py que citam README.md, com o mesmo motivo `teste-le`.
- Os descendentes 93308382 e fa93f622 só mudam docs/qa/ e docs/security/ (pareceres do QA e da segurança), fora do código.

## Verificação
- `bin/forge-mutante --processos 1 --ids M7,M12,M16 tests/mutantes/v0480-ambiente-recriacao.json` no 310fdb29: M7 `morreu` (:198), M12 `morreu` (:198), M16 `morreu` (:194), rc 0.
- `bin/forge-mutante --conferir --base a1971853`: "conferidas: o trecho de cada spec do diff está no lugar".
- `python3 -m unittest tests.test_forge_mutante.ConferirTodas tests.test_reval_delta`: 15 testes, OK (eram as sondas S1 e S2 da rodada anterior, então FAILED).
- ci: 310fdb29b6f82d875c5a04d10384716fd6350c2c verde
- suíte: 310fdb29b6f82d875c5a04d10384716fd6350c2c rc=0 módulos=test_forge_mutante,test_reval_delta
- Run 46170588506 do CI: suíte partes 1/5 a 5/5, bateria (passos), bateria (verificações longas), bateria (python 3.14), instalação e teto de pulados em success; só bateria (pareceres) e bateria vermelhas, à espera dos pareceres.

## Parecer
Aprovado. O delta é só de teste e spec, alinha os três mutantes à linha nova sem afrouxar nenhum (os três seguem mortos) e corrige a contagem que derrubava a suíte 1/5. Com o CI do head verde, os dois bloqueantes da rodada anterior estão fechados. A2 e A3 da 1.ª rodada (filtro do ambiente no subprocesso de tests/test_ambiente_recriacao.py:219 e `+ ""` na :277) continuam recomendados e viram cartão depois do merge.
