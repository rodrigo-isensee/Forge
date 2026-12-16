---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-simplifica-briefs-lote1-parecer
commit: d8258f80fe2dcb13f2b08e5fac22c15e727288eb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049 (E1.2542, revalidação do E1.2507, PR 1559)

Revalidação (H3, R-REVIEW): li só a saída de `forge-check parecer delta docs/security/v049-simplifica-briefs-lote1-parecer.md`, intervalo `1f6fae54..9a75ff5b` (de `d8258f80` a `9a75ff5b` só o parecer do review). No domínio: `skills/briefs-e-conferencia/envio-de-parecer.md`, `skills/checagem-do-brief/por-tema.md`, `tests/test_forge_check_pr.py`; fora: o fragmento do changelog. `bin/` intocado.

## Gatilhos
Gatilhos: controle do Forge (prova do parecer nos briefs dos portões, PARECER-LE-O-CI, FC-PR-PARECER-FORJADO)

## Achados

## Sondas

## Detalhe dos achados
Achados da rodada anterior (parecer em `1f6fae54`):
- A1 resolvido: `skills/checagem-do-brief/por-tema.md:9` e `skills/briefs-e-conferencia/envio-de-parecer.md:17` dizem "Aprovado com o CI do `commit:` pendente não se emite"; com CI pendente, só o reprovado. O aprovado exige `rc=0` do `pr --previo`, que cobra a linha `- ci:` (a S1 vira `test_s1_aprovado_sem_a_linha_ci_so_o_previo_recusa`).
- A2 resolvido: o `forge-check pr <pedido> --previo` volta a ser a prova em todo caso, com o esperado por caso e "única violação" (reprovado: a do veredito; sem PR: a da linha `ci:`). Qualquer linha extra (fora do HEAD, `commit:` desatualizado, blob, divergente) quebra o esperado, então validade e forja voltam a ser cobradas antes do QA; não há afrouxamento a levar ao dono. A S2 vira `test_s2_parecer_nao_commitado_so_o_previo_recusa`.
- A3 resolvido: a proposta em patch sem PR tem prova escrita (`rc!=0` com a linha `ci:` como única violação, e o parecer cita a prova do autor no lugar do CI).

Teste: `tests/test_forge_check_pr.py:730` (`ProvaDoParecerPorCaso`), igualdade exata da lista de violações; rodei a classe nesta cópia: 4 testes, OK. Nota sem achado: o `--previo` não distingue "CI pendente" de "sem PR" (as duas dão a mesma violação `ci:`); o texto manda o relatório citar o estado lido, e o merge segue barrado pelos checks exigidos.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, leitura estática do delta, a classe de teste nova rodada localmente, `gh pr checks 1559` e `gh run view`. CI do Revisar-sha (run 49775236592, `headSha` d8258f80) concluído em sucesso; CI do head `9a75ff5b` (só parecer depois do Revisar-sha) verde fora `bateria (espera parecer)`; suíte inteira só no CI. Sem varredura de segredos a fazer: o delta é texto de skill e teste.

## Parecer
Aprovado.

- ci: d8258f80fe2dcb13f2b08e5fac22c15e727288eb verde
