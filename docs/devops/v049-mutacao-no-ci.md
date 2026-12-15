---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: eab99886961850cabf050745037d7545b35a0be8
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-14
---
# Review de devops: v049-mutacao-no-ci (PR 1447, E1.2173), revalidação da volta 4

Revalidação só do delta `e8bff49d..eab99886`: um arquivo de código, `tests/test_suite_partes.py` (`partir_o_ci` guarda o bloco sem id como `<sem id N>`; S10 e S11 no subTest da F6). `.github/` não mudou no intervalo (`git diff e8bff49d eab99886 -- .github` vazio), então o parecer anterior sobre `.github/workflows/ci.yml` (aprovado, volta 2) segue valendo. O head do PR traz por cima só os pareceres de segurança e de review (diff só em `docs/`).

- ci: eab99886961850cabf050745037d7545b35a0be8 verde (run 49360138885, `headSha` conferido: suíte 1 a 10/10, `mutação (lista das specs)`, `mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)`, instalação, teto de pulados, verificações longas, python 3.14, `árvore já provada na develop` em success; só `bateria`, `bateria (pareceres)` e `catraca` esperam o parecer ou o rótulo)
- contagem: 0 bloqueante, 1 recomendado

## Achados
- A1 (recomendado) .github/workflows/ci.yml:1 · `actionlint` e `zizmor` ausentes nesta estação, então o workflow não foi lintado localmente; o CI verde cobre o delta. Instalar por `scripts/preparar-estacao.sh`.

## Delta
- `tests/test_suite_partes.py`: teste de controle, fora do domínio de devops; lido só pelo vínculo com o workflow. A mudança falha fechado (bloco sem id lido vira `<sem id N>` e a F6 o vê), não afrouxa nenhuma verificação, não toca `permissions:`, `uses:`, `needs:`, segredos nem `timeout-minutes`, e não usa `continue-on-error`, `[skip ci]` nem teste pulado (`R-VERIFY`). Sem custo novo (`R-CUSTO`); nada escreve na `main` (`R-MAIN`).
- O CI do `Revisar-sha` roda a suíte inteira, incluindo `FiacaoDoCI`, em verde.

## Parecer
Aprovado. Sem mudança de `.github/` neste delta; nenhum push de workflow novo a pedir ao dono.
