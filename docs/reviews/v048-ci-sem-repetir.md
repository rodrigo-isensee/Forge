---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ci-sem-repetir
commit: 3c0992b518c983e0fbd7058b1f60a35f18b0ae13
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.487, PR #1015, revalidação da volta 1, CI-SEM-REPETIR E14.373)

## Escopo lido
- Delta lido por `forge-check parecer delta docs/reviews/v048-ci-sem-repetir.md` (intervalo `6d3fdc2a..cfad452c`): `.github/workflows/ci.yml`, `scripts/ci-reaproveita.py` (novo, 38 linhas), `tests/test_ci_workflow.py`, `tests/mutantes/v048-ci-sem-repetir.json` e `-2.json` (27 mutantes), `docs/devops/ci-tempos.md` (DEPOIS), `docs/indice-forge.md`, `changelog.d/v048-ci-sem-repetir.md`. Código revisado em `3c0992b5`; `73af0ffc` e `cfad452c` só mudam `docs/devops/ci-tempos.md`.
- Tamanho (H1): ci.yml +20 linhas líquidas e o script de 38, abaixo do teto; um comportamento só.

## Revalidação dos achados da 1ª rodada
- A1 (exclusão larga): estreitada a pareceres `.md` direto nas 4 pastas, sem `_`, fora de subpastas, e não citados em tests/. Resolve `_modelo.md`, `ameacas/`, `aceites/` e `docs/pedidos`. Não resolve o caso que a própria A1 citava: test_decisor.py:207-210 lê `docs/security/release-0.47.15.md` e `heredoc-donos.md` montando o caminho por partes, e o `grep -rqF` do caminho inteiro não o acha (S1). Continua bloqueante.
- A2 (base pelo estado atual do PR): resolvido. A base vem do artefato `base-<BASE_SHA>-<tentativa>` gravado pelo próprio run; conferi no run 46289138348 do `3c0992b5` o artefato `base-6cf0da50...-1`. A cadeia (run anterior também reaproveitado) fica consistente, porque cada elo exige a mesma base.
- A3 (`sem_manutencao`): resolvido; `tests.test_ambiente_git.LeituraEstatica` passa.
- A4 (gh falso frouxo): resolvido. O falso só responde a consulta exata e os filtros moram em `scripts/ci-reaproveita.py`, com status, path, repositório, último id, expirado, nome da base, conclusão e regex dos jobs exercitados e com mutante.

## Checklist (regras de leitura, só o delta)
1. Escopo: faz o que o pedido manda; checks exigidos com o mesmo nome; nenhum teste sai.
3. Legibilidade: o script é pequeno, uma função por filtro, falha fechada com `except` comentado.
4. Falha fechada: o laço sobre `git diff --name-only` parte de `so_parecer=true`, e um `git diff` que falha não entrega nenhuma linha. Aí o laço não roda e a prova passa (S2, A5). Hoje não há gatilho, porque o checkout usa `fetch-depth: 0` e o head é pai do merge; por isso fica como recomendado.
7. Testes: o passo real roda num repositório descartável; os casos negativos cobrem cada classe de caminho e cada guarda do envio.
11. Teste de ausência: o "não citado em tests/" é um teste de ausência por substring do caminho inteiro e não acha o caminho montado por partes (A1).
12. Falso de `gh`: confere a consulta exata (nome do endpoint e `head_sha`), como o passo faz.

## Verificadores
- ci: 3c0992b518c983e0fbd7058b1f60a35f18b0ae13 verde (run 46289138348 do ci.yml, suíte inteira: 5 partes de 5,7 a 16,1 min e o teto em success; `bateria (pareceres)` e catraca à parte). O head `cfad452c` (run 46292046920) também está verde, já com a suíte reaproveitada.
- Testes afetados, rodados aqui: `python3 -m unittest tests.test_ci_workflow tests.test_ambiente_git.LeituraEstatica`: 19 testes, OK.
- Mutantes: `bin/forge-mutante <spec> --base 6d3fdc2a --processos 1`, uma spec por vez (juntas, a ferramenta recusa os ids repetidos entre specs): os 14 da 1ª e os 13 da 2ª morreram. `--conferir --base 6d3fdc2a`: trechos no lugar. `--cobertura --base 6d3fdc2a`: aponta "não coberto: .github/workflows/ci.yml" (a ferramenta não lê as guardas do yml), e as guardas do yml têm mutante declarado e morto.
- DEPOIS: medido de verdade. Conferi o run 46291091410 (`73af0ffc`, só ci-tempos.md): partes de 6 a 8 s, teto 22 s, run de 9,7 min (17:42:24 a 17:52:06), quase tudo fila. Bate com o doc.

## Achados
- A1 (bloqueante) .github/workflows/ci.yml:281 · o "não citado em tests/" busca o caminho inteiro, mas test_decisor.py:207-210 lê docs/security/release-0.47.15.md e heredoc-donos.md por partes; mudar ou apagar um deles reaproveita a suíte sem rodar o teste que quebra (S1). Busque também pelo nome do arquivo.
- A5 (recomendado) .github/workflows/ci.yml:282 · `so_parecer=true` antes do laço: se o `git diff` da substituição de processo falha, nenhuma linha entra e a prova passa com código mudado (S2); grave a lista com `|| so_parecer=false` antes do laço.

## Sondas
- S1 · `grep -rqF -- docs/security/heredoc-donos.md tests/` (e release-0.47.15.md) e o regex do passo sobre o mesmo caminho · espera: rc 0 (citado: lido por test_decisor.py:208) · obtido: rc 1 nos dois e regex aceita: o envio só com esse arquivo reaproveita
- S2 · `provada({"codigo.py": "a = 99\n"}, HEAD_SHA="f"*40)` no harness de tests/test_ci_workflow.py · espera: provada=false · obtido: provada=true (com HEAD_SHA certo: provada=false)

## Parecer
Reprovado. A2, A3 e A4 estão resolvidos, o script novo é pequeno e testado, os 27 mutantes morrem e o DEPOIS foi medido de verdade. Falta só a A1, no caso que a 1ª rodada já citava:
- A1: hoje o filtro procura em tests/ só o caminho inteiro. Sugestão: procurar também o nome do arquivo (`${f##*/}`) e falhar fechado em qualquer ocorrência, com um caso no teste que monte o caminho por partes (como test_decisor.py:208). Bloqueia.
- A5: vira cartão depois do merge. Como custa uma linha, pode entrar nesta volta.
