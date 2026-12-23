---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-conferir-spec-do-arquivo
commit: cb75327556c36135066cf1e8b475678fbe3ce2e8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049 (E1.3489, PR 1678, E1.3447)

- ci: cb75327556c36135066cf1e8b475678fbe3ce2e8 verde

Run 51395724202 no head revisado, concluído com sucesso: suíte 10/10, mutação das seis specs do diff, instalação e catraca. Só `bateria` segue pendente, à espera dos pareceres.

## Revalidação
Delta lido: `forge-check parecer delta docs/reviews/v049-conferir-spec-do-arquivo.md`, intervalo `f883757d..cb753275` (voltas 1 e 2, três commits de código e teste). O resto não foi relido; a primeira rodada, sobre o diff inteiro, está neste arquivo no commit `fe5d6808`. O revisor não é o autor.

- **`bin/forge-mutante` mudou só na docstring de `conferir`: sim.** Comparei a árvore sintática das duas versões sem as docstrings: idênticas. A linha longa foi quebrada e a saída 0 agora diz "sem nada a conferir", o que resolve o A1 da primeira rodada.
- **A mensagem de sucesso e os valores esperados voltaram ao texto revisado: sim.** A volta 1 mudou a mensagem e seis asserções; a volta 2 desfez tudo. No delta acumulado não sobra diferença na mensagem nem em asserção que já existia. O A2 continua aberto, como recomendado.
- **O caso novo prova a guarda "o `--base` sem `--rev` acha a spec nova não versionada" (`tests/mutantes/v049-mutante-arvore.json:71`): sim.** Com `--base` no commit antigo, `lib.py` está no diff e a spec também entra pelo arquivo tocado; por isso a asserção antiga já não isolava a guarda (leitura). Com `--base HEAD`, só a spec é nova e apenas a lista da árvore a traz. No log do CI, o mutante dessa guarda morreu em `bin/forge-mutante:1381`, e o único teste declarado dele é este.
- **As duas guardas reescritas** (`tests/mutantes/v049-mutante-arvore.json:28` e `tests/mutantes/v049-mutante-ancora-trecho-do-dono-2.json:7`) só mudaram o texto, que agora descreve o que o teste cobra. `de`, `para` e testes são os mesmos.
- **As duas specs que na primeira rodada eu só tinha lido** agora rodaram no CI do head: todos os mutantes delas morreram (8 e 6).

## Afrouxamento real
Não. O código executável é o mesmo já aprovado, nenhuma asserção saiu ou ficou mais frouxa, nenhum mutante saiu, e o teste ganhou um caso. `docs/regras/` e `tests/config.json` não mudam.

## Testes do revisor
- O teste do caso novo e os dois que matam as guardas reescritas: 3 testes, OK.
- `bin/forge-mutante --conferir --base 4a1ecb57 --rev HEAD`: saída 0.
- Mutação e suíte: só pelo CI, sem rodada local.

## Achados
- A2 (recomendado) bin/forge-mutante:1417 · O sucesso do `--base` ainda diz "o trecho de cada spec do diff está no lugar", mas a conferência inclui specs fora do diff. Citar também as do arquivo tocado.
- A3 (recomendado) bin/forge-mutante:1311 · Com `--rev HEAD`, o modo do forge-abrir-pr, cada spec é lida por um `git show` aqui e de novo em `ids_repetidos`: 21 s na base e 42 s no head, máquina carregada (medido na primeira rodada). Guardar a primeira leitura.

## Sondas

## Parecer
Aprovado no head `cb753275`. O delta é de texto e de um caso de teste, que isola a guarda que tinha perdido a prova. O A1 está resolvido; A2 e A3 seguem recomendados e não devolvem a entrega.
