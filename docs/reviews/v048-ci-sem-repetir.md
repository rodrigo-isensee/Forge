---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ci-sem-repetir
commit: 4f0860d7cde7e53f5e601f0ff3bbe12f5947c31f
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.502, PR #1015, revalidação da volta 2, CI-SEM-REPETIR E14.373)

## Escopo lido
- Delta lido por `forge-check parecer delta docs/reviews/v048-ci-sem-repetir.md` (intervalo `3c0992b5..4f0860d7`): `.github/workflows/ci.yml`, `docs/devops/ci-tempos.md`, `tests/mutantes/v048-ci-sem-repetir-2.json`, `tests/test_ci_workflow.py`. Nada fora dele.
- Tamanho (H1): ci.yml +2 linhas líquidas; um comportamento só.

## Revalidação dos achados da volta 1
- A1 (caminho montado por partes): resolvido. A linha 283 também procura `${f##*/}` em tests/; `grep -rlF heredoc-donos.md tests/` e `release-0.47.15.md` acham test_decisor.py. O teste novo `test_arquivo_citado_so_pelo_nome_roda_a_suite` mata o mutante que tira essa busca (conferi à mão).
- A5 (git diff que falha): o comportamento está certo, mas quem o garante é o here-string, não a guarda nova. Com `lista` vazia, `<<< "$lista"` entrega uma linha vazia, que o regex recusa. Tirar o `|| so_parecer=false` (linha 280) ou o `[ "$so_parecer" = true ] || break` (linha 282) deixa `tests.test_ci_workflow` inteiro verde (S2). Por isso as duas guardas ficam sem teste e sem mutante (A7).
- Spec 2 renumerada M15 a M27: ok, `--conferir` passa nela.
- DEPOIS em ci-tempos.md: 23 s para o teto, igual nas linhas 27 e 28.

## Checklist (regras de leitura, só o delta)
1. Escopo: o delta faz o que A1 e A5 pediam, nada além.
4. Falha fechada: o here-string falha fechado sozinho. A guarda da linha 280 só faria diferença se o `git diff` imprimisse parte da lista e depois falhasse, e nenhum teste exercita esse caso.
7. Testes: o caso da A1 está coberto. O caso da A5 passa sem a guarda: o primeiro assert usa `ANTES` inexistente, que o `git cat-file` (linha 278) já barra; o segundo cai no regex.
11. Teste de ausência: a busca pelo nome do arquivo amplia o "não citado em tests/" e erra para o lado seguro (só roda a suíte a mais).

## Verificadores
- ci: 4f0860d7cde7e53f5e601f0ff3bbe12f5947c31f vermelho. No run 46293729949 do ci.yml, `suíte (python 3.12, parte 4/5)` falhou em `test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes`: `['tests/mutantes/v048-ci-sem-repetir.json: M8'] != []` (A6).
- Testes afetados, rodados aqui: `python3 -m unittest tests.test_ci_workflow`: OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-ci-sem-repetir.json --base 3c0992b5 --processos 1`: M8 inválido ("o trecho aparece 0 vezes"), M5 sobreviveu, os outros 12 morreram. `--conferir --base 3c0992b5` passa só porque confere apenas a spec editada (a 2); a 1 não foi editada. `--cobertura` não lê as guardas do yml.

## Achados
- A6 (bloqueante) .github/workflows/ci.yml:283 · a troca desta linha apagou o trecho do M8 da spec 1 (mutantes/v048-ci-sem-repetir.json:79): o M8 sai inválido e a parte 4/5 do CI falha (S1). Com a linha 280, o M5 (o do cat-file) passou a sobreviver. Ajuste os dois na spec.
- A7 (bloqueante) .github/workflows/ci.yml:280 · as guardas novas das linhas 280 e 282 estão sem mutante declarado, e tirá-las não derruba nenhum teste (S2): o here-string já falha fechado. Teste a 280 com um git falso que imprime um parecer e sai com 1, e declare o mutante; a 282 é só atalho e pode sair.

## Sondas
- S1 · `bin/forge-mutante tests/mutantes/v048-ci-sem-repetir.json --base 3c0992b5 --processos 1` · espera: 14 morreram · obtido: M8 inválido (trecho 0 vezes), M5 sobreviveu; CI run 46293729949 parte 4/5 vermelho no mesmo M8
- S2 · trocar no ci.yml `"$HEAD_SHA") || so_parecer=false` por `|| true`, e `[ "$so_parecer" = true ] || break` por `true`; `python3 -m unittest tests.test_ci_workflow` · espera: FAILED · obtido: OK nos dois

## Parecer
Reprovado. A A1 está resolvida e testada, a spec 2 e o doc de tempos estão certos. Dois achados bloqueiam:
- A6: o CI do head está vermelho porque o M8 da spec 1 aponta para um trecho que a correção da A1 mudou, e o M5 virou sobrevivente. Atualize o `de` do M8 para a linha nova e reveja o M5: troque o mutante ou tire o `cat-file`, que ficou redundante. Bloqueia.
- A7: as guardas da A5 não têm teste que as prove. Teste a linha 280 com um git falso (o harness já põe o gh falso no PATH) que imprime `docs/reviews/b.md` e sai com 1; espere `provada=false` e declare o mutante. Tire a linha 282 ou declare um mutante dela que morra. Bloqueia.
