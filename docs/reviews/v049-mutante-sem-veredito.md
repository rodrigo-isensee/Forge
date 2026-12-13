---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-sem-veredito
commit: 6fc8c3229619308977e9f795516253d3990b4705
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049 (E1.1319, PR 1380, revalidação no delta 5af33ef4..6fc8c322)

- ci: 6fc8c3229619308977e9f795516253d3990b4705 verde
- delta lido: `forge-check parecer delta docs/reviews/v049-mutante-sem-veredito.md` · revalida: sim, só `tests/test_forge_mutante.py` (domínio do review) mudou depois do parecer de 5af33ef4; o resto do delta são os três pareceres (`docs/reviews/`, `docs/qa/`, `docs/security/`).

## Achados
- A1 (recomendado) bin/forge-mutante:1435 · `prontos` é contado depois do `encerrar_todos()`: o teste morto pelo SIGKILL pode terminar o futuro antes da soma e entrar como pronto (`1 de 2` no lugar de `0 de 2`), o que também deixa o teste novo sujeito a corrida sob carga. Contar antes do `encerrar_todos()`.
- A2 (recomendado) tests/test_forge_mutante.py:834 · o subteste do SIGHUP confere rc, motivo, `rc=` do log e $TMPDIR limpo, mas não que o processo de teste morreu; hoje só o subteste do SIGTERM antigo prova isso (mesmo ramo). Afirmar o pid morto também no laço novo.

## Sondas

## Parecer
Aprovado no head 6fc8c322. O delta de código é um só commit (`test(mutante)`, 5 linhas em `tests/test_forge_mutante.py:834-842`): o subprocesso do teste do sinal passa a rodar com `FORGE_ENTRADA=push`. Nenhuma linha de `bin/` mudou.

A variável não esconde o que o teste prova. Em `bin/forge-mutante` ela só é lida em `esperar_a_vez` (linha 1617), a porta antes da rodada: pula o pedido de vez ao semáforo e a medida de carga (`teto_sem_vez`), que numa máquina cheia faziam a ferramenta sair 2 antes de o teste subir. O caminho que o teste exercita (o sinal durante a rodada, o tratador de SIGTERM/SIGHUP, o `SystemExit(128 + sinal)`, o motivo "sem veredito" com `0 de 2`, a penúltima linha do log e o `rc=` final, a pasta de trabalho apagada) não lê `FORGE_ENTRADA`, e as afirmações do teste seguem as mesmas. Fica até mais forte: o `assertIsNone(p.poll(), ...)` antes do sinal deixa de falhar por carga e passa a falhar só por defeito.

Mutação oficial no 6fc8c322 (log do autor, `/root/.forge-contrib/mutante-1306.log`, spec `tests/mutantes/v049-mutante-sem-veredito.json`): os quatro mutantes declarados morreram (`bin/forge-mutante:1434`, `:298`, `:1283`, `:1435`). CI do head verde fora `bateria (pareceres)`, `bateria` e `catraca`. A1 e A2 seguem como recomendados da rodada anterior, sem mudança no delta.
