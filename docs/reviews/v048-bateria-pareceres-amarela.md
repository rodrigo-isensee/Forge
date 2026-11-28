---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-bateria-pareceres-amarela
commit: 35ea891235dc7844814674ab2a5247683027a632
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 · espera amarela da bateria (pareceres), volta 1 (E14.32, E14.2)

Revalidação do PR #971 (rascunho) no head 35ea8912. A 1.ª rodada (head 9e04af04) reprovou com A1 (commit inexistente e commit só de parecer viravam espera) e A2 (guardas sem mutante nem teste do ramo).

## Delta lido
`forge-check parecer delta docs/reviews/v048-bateria-pareceres-amarela.md`: intervalo 9e04af04..35ea8912, no domínio `tests/catraca.py`, `tests/mutantes/v048-bateria-pareceres-amarela.json` e `tests/test_catraca.py`. Fora do domínio: os pareceres de QA, segurança e review da 1.ª rodada.

## Conferência dos achados da 1.ª rodada
- A1 (1.ª rodada): resolvido. Em tests/catraca.py:2138, só entra em `velhos` o motivo `desatualizado: ... mudou depois do parecer`, que só sai da última linha de `commit_vale` (bin/forge-check:963). "Commit não existe" (:937), "não foi possível comparar", "não comparei" (:958) e o AQ-5 (:972) ficam de fora. Sem `commit:` válido, `veredito_do_parecer` devolve None e o parecer segue como defeito, então o `fc.COMMIT.match` removido não fazia falta.
- A2 (1.ª rodada): resolvido. M5 (:2135), M6 (:2164), M7 (:2148, `so_velhos`) e M8 (:2172) estão declarados. Cada um tem teste de comportamento do ramo de falha. M2 e M3 foram realinhados.
- `so_velhos` é uma fonte única para os dois retornos, que antes duplicavam a expressão. Os testes novos são 7, não 6 como diz o brief. Os de subprocesso limpam o ambiente e chamam o Python com `-I`.

## O que foi rodado
- `python3 -m unittest tests.test_catraca.EsperaNaoEVermelho`: 26 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-bateria-pareceres-amarela.json` (rev 35ea891235dc): M1, M2, M3, M5, M6, M7 e M8 morreram.
- `python3 -m unittest tests.test_forge_mutante.ConferirTodas`: FAILED (failures=1). É o mesmo vermelho do CI (A1 abaixo).
- Mutante não declarado na cópia do head, com `and "mudou depois do parecer" in veredito[1]` tirado de :2138: os testes de EsperaNaoEVermelho e de ParecerReprovadoBarraSempre seguem verdes (A2).
- Sondas S1 a S3 refeitas no head, num teste próprio sobre o mesmo harness (`EsperaNaoEVermelho`).

## Achados
- A1 (bloqueante) tests/catraca.py:2165 · o delta reescreve :2165 e :2173 sem alinhar M26/M27 (v0481-espera-amarela-5.json:6,16), que miram essas linhas; com o M1 de v0481-espera-amarela.json:6 (:2177), o CI fica vermelho (parte 4/5, ConferirTodas). Realinhe ou aposente as três specs.
- A2 (recomendado) tests/catraca.py:2138 · a 2.ª metade da condição (`"mudou depois do parecer" in`) não tem teste: sem ela, nenhum teste fica vermelho. O ramo `desatualizado: não comparei` (bin/forge-check:958) cairia em espera. Falta um teste com base trazida que dê esse motivo e saia 1.

## Sondas
- S1 · hooks/novo.py commitado, QA aprovado commitado, review reprovado com `commit:` = sha40 desse commit só de parecer, `--modo pareceres` · espera: rc 1 · obtido: rc 1, sem "espera"
- S2 · hooks/novo.py commitado, review reprovado com `commit: 0000000000000000000000000000000000000000`, `--modo pareceres` · espera: rc 1 · obtido: rc 1, sem "espera"
- S3 · hooks/novo.py, review reprovado e código mudado depois do parecer, `--modo pareceres` · espera: rc 3 · obtido: rc 3

## CI
- ci: 35ea891235dc7844814674ab2a5247683027a632 vermelho. Run 46175439931 concluído: `suíte (python 3.12, parte 4/5)` com failures=1 (A1). As partes 1, 2, 3 e 5, os passos, a instalação e as verificações longas estão verdes. `bateria (pareceres)`, `catraca` e `catraca (conferência)` esperam o parecer ou o rótulo. Sem o CI verde, este parecer não aprova.

## Parecer
Reprovado só por A1. A lógica do delta está certa: os dois bloqueantes da 1.ª rodada caíram, como mostram as sondas S1 e S2 e os mutantes M5 a M8. Falta alinhar as specs antigas cujo `de` a 1.ª rodada tirou da fonte, para a suíte do CI ficar verde. A2 vira cartão depois do merge.

Tamanho do delta: cerca de 10 linhas de código em tests/catraca.py, um comportamento só, dentro do H1. Commits em Conventional Commits em português, um por mudança coerente.
