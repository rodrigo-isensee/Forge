---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-log-por-branch
commit: b7627aab83a1d9fc520310aef65aef095ad04fce
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-06
---
# Review: v049, PR 1277 (MUTANTE-LOG-SOBRESCRITO-ENTRE-AGENTES)

Etapa E1.702. Lido o diff `6783ca1b..b7627aab` (`bin/forge-mutante`, `bin/forge-testes`, `tests/test_forge_mutante_log_branch.py`, `tests/test_testes_tocados.py`, `tests/mutantes/v049-mutante-log-por-branch.json`, `changelog.d/v049-mutante-log-por-branch.md`) e o corpo do PR.

## Achados
- A1 (recomendado) bin/forge-check:5691 · o PQ do autor gerado pelo brief segue com `--mutantes ${TMPDIR:-/tmp}/forge-mutantes.log` (PROVAS_DO_PQ, :4275), o nome comum do cartão, e nenhuma skill manda usar `--log`; ligar o PQ ao log por branch e citar `--log` em skills/qa-testing/comandos.md:34 vira cartão.
- A2 (recomendado) tests/test_forge_mutante_log_branch.py:65 · o ataque em 5c0b189b cai só porque `--log` não existe (argparse sai 2), sem mostrar dois itens sobrescrevendo o mesmo log; vale como teste de regressão, mas o ataque do cartão não ficou reproduzido.

## Sondas

## Parecer
**Aprovado.** Faz o que a E1.688 pede, um comportamento só: com `--log` e SPEC, a rodada vai também a `$TMPDIR/forge-mutantes-<branch sanitizada>.log` com `head=`, `branch=`, a saída e `rc=` (`com_log`, `bin/forge-mutante:1029`), forma compatível com o leitor `motivo_da_prova` (`bin/forge-check:4320`, 1.ª linha `head=`, última `rc=0`; a 2.ª `branch=` não atrapalha). O log existente só se reusa com a 2.ª linha `branch=<a mesma>` (`:1011`); a recusa (outra branch com o mesmo nome sanitizado, link simbólico com `O_NOFOLLOW` na leitura e na gravação, HEAD sem branch) sai 2 antes de `esperar_a_vez`, sem rodar nem escrever (`:1509`). Sem `--log`, nada muda (`:1516`).

- Desenho: `Eco` duplica o `sys.stdout` só durante a rodada; o `--processos` usa `ThreadPoolExecutor` (`:1175`), então os prints dos trabalhadores passam pelo mesmo `redirect_stdout`. Arquivo criado com `0o600`.
- Tamanho: 69 linhas no `bin/forge-mutante` (docstring de uso incluída), um comportamento, dentro do H1. A linha de `bin/forge-testes` (mapa) é a ampliação decidida na E1.700, só dado, sem guarda.
- Guardas do diff: `if not branch` (M1), `O_NOFOLLOW` na leitura (M2) e na gravação (M4), `if dono !=` (M3), `if isinstance(log, str)` (M5), `if args.log and not args.spec` (M6), `if log:` (M7), o ternário do `args.log` (M8); um mutante por linha, cada um com teste de comportamento do ramo de falha, subprocesso com `-I` e ambiente limpo (`sem_manutencao`). Mutação não rodada aqui (ordem do brief); a catraca (conferência) do CI está verde.
- Ataque antes do conserto: o arquivo de teste em `5c0b189b` sobre a árvore daquele commit: `Ran 4 tests ... FAILED (failures=4)` (A2 sobre a forma). No head: `Ran 7 tests in 4.186s OK`.
- Fragmento `changelog.d/v049-mutante-log-por-branch.md` presente; corpo do PR com a ampliação justificada.
- CI do head: run 47600171555 (headSha b7627aab), suíte 10/10, instalação, verificações longas, passos e catraca (conferência) verdes; só `bateria (espera parecer)` pendente, como se espera.

- ci: b7627aab83a1d9fc520310aef65aef095ad04fce verde
