---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ci-sem-repetir
commit: a55f240f6ab5cc3cda108d0d6525d65c5413e07e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.585, PR #1015, revalidação da volta 3, CI-SEM-REPETIR E14.373)

## Escopo lido
- Li o delta que `forge-check parecer delta docs/reviews/v048-ci-sem-repetir.md` mostra (intervalo `4f0860d7..a55f240f`, commit a55f240f, E14.517): `.github/workflows/ci.yml`, `tests/mutantes/v048-ci-sem-repetir.json`, `tests/mutantes/v048-ci-sem-repetir-2.json`, `tests/test_ci_workflow.py`. Não reli nada além disso.
- Tamanho (H1): no ci.yml, 1 linha líquida a menos. Um comportamento só.

## Escopo acusado pela conferência da entrega
- `scripts/ci-reaproveita.py` (commits afad3634 e 3c0992b5, E14.409): faz parte necessária da entrega. Os passos do `arvore` em ci.yml:286, 288 e 289 o chamam para filtrar a resposta da API. `tests/test_ci_workflow.py:60` o copia para o harness. Os mutantes M23 a M27 da spec 2 o cobrem. Se ele sair, o reaproveitamento quebra.
- `docs/indice-forge.md` (+1 linha, 3c0992b5): também é necessário. Todo script versionado em `scripts/` precisa de uma linha nesse índice, que `tests/test_indice_forge.py` confere e `scripts/gerar-derivados.py` gera. Sem a linha, a suíte fica vermelha.
- Os dois ficam. O que falta é declará-los no brief do autor, uma lacuna de declaração e não de código.

## Revalidação dos achados da volta 2
- A6: resolvido. O `de` do M8 aponta agora para `grep -rqF -- "${f##*/}" tests/; then` (ci.yml:282), e o M8 morre. O M5 ficou declarado como `equivalente`, e a justificativa se sustenta: sem o `git cat-file`, o `git diff` do commit ausente falha, e o `|| so_parecer=false` da linha 280 deixa a prova falsa. Quem prova esse ramo é o M28.
- A7: resolvido. A linha 280 ganhou o teste `test_git_diff_que_imprime_um_parecer_e_sai_com_1_deixa_a_prova_falsa`. Nele, um git falso imprime `docs/reviews/b.md` e sai com 1. O M28 (`|| true`) morre nesse teste. O atalho da linha 282 saiu, como pedi.
- A busca `grep -rqF -- "$f" tests/` saiu, porque a busca por `${f##*/}` a contém: quem cita o caminho também cita o nome. A falha continua fechada, e o M8 cobre a linha.

## Checklist (regras de leitura, só o delta)
1. Escopo: o delta faz o que A6 e A7 pediam, nem mais nem menos.
4. Falha fechada: a lista parcial de um `git diff` que falha não prova mais "só parecer", e o teste novo o mostra.
7. Testes: a guarda nova tem teste do ramo de falha, um subprocesso com o git falso no PATH do harness.
11. Teste de ausência: com a busca pelo nome, o "não citado em tests/" ficou igual ou mais largo, e o erro possível só roda a suíte a mais.
12. Git falso: imita só o subcomando `diff` (pelo `$1` exato) e repassa o resto ao git real. Não é mais frouxo que o script.

## Verificadores
- ci: a55f240f6ab5cc3cda108d0d6525d65c5413e07e verde
- Run do CI: 46298278395 do ci.yml, headSha a55f240f, conclusion success. As 5 partes da suíte, o teto de pulados, a instalação e os passos estão em pass no `gh pr checks 1015`.
- Testes afetados, rodados aqui: `python3 -m unittest tests.test_ci_workflow tests.test_indice_forge` deu 30 testes OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-ci-sem-repetir.json --base 4f0860d7 --processos 1` mata todos, fora o M5, declarado equivalente. Na spec 2, todos morrem, o M28 incluso. `bin/forge-mutante --conferir --base 4f0860d7`: "o trecho de cada spec do diff está no lugar".

## Parecer
Aprovado. A A6 e a A7 estão resolvidas, e o CI do head está verde. `scripts/ci-reaproveita.py` e `docs/indice-forge.md` ficam: o primeiro é chamado pelo ci.yml, e o segundo é exigido pela suíte.
