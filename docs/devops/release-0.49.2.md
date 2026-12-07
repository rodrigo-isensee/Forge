---
tipo: revisao-devops
contrato: 1
pedido: release-0.49.2
branch: melhoria/v049-marca-0492
commit: c03e6b31c8e6ca0fd358cb646a73b33a07b84c94
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-07
---
# Parecer de devops: marca da 0.49.2 e a leva inteira contra a main (PR 1304, E2.3)

Gatilho: a leva muda `.github/workflows/`. Escopo lido: `origin/main..c03e6b31` em `.github/`, `.githooks/`, `hooks/` e `scripts/`, mais os `bin/` que o CI chama. Veredito: aprovado no head c03e6b31.

- ci: c03e6b31c8e6ca0fd358cb646a73b33a07b84c94 verde

Os checks do head (execução 47912255561, evento de PR, sha conferido) estão todos concluídos e verdes: a bateria em 10 partes, o job do segundo Python, a instalação, o teto de pulados, a conferência da catraca e a árvore já provada. Pendente só `bateria (espera parecer)`, que espera este parecer, como o brief prevê. Os de push na `develop` ficam pulados em PR. O PR 1304 tem base `develop` (a promoção para a `homolog` é por PR próprio); a leitura contra a `main` vale para o PR `homolog` para `main` seguinte.

## O que a leva muda no CI e na máquina
- Workflows (PR 1286, Dependabot): 3 passos `actions/setup-node` em `ci.yml` (jobs do segundo Python e da suíte) e `diario.yml`, do pino 4.4.0 para `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0`. O SHA confere com a tag v7.2.0 da action (`gh api repos/actions/setup-node/git/ref/tags/v7.2.0`). Só pino e comentário mudam; `permissions`, `concurrency`, `timeout-minutes` e `if` ficam intactos. Parecer próprio: `docs/devops/v049-dependabot-setup-node-7.md`. `.github/dependabot.yml` não muda.
- `.githooks/pre-push`: a espera do semáforo (`FORGE_SEMAFORO_ESPERA_S`) agora só aceita inteiro de 1 a 999999; valor inválido cai no padrão de 300 s com aviso, em vez de quebrar a conta aritmética e deixar o semáforo órfão. Mudança só endurece; sintaxe e `shellcheck` limpos; `tests/test_pre_push_semaforo.py` 17 passam.
- `hooks/pesado.py`: folga de memória do semáforo de 3 para 4 GB, por decisão do dono registrada no comentário. Só admite menos tarefa pesada ao mesmo tempo; não toca no CI.
- `scripts/pesos-do-ci.py`: `--conferir` passa a comparar o peso de cada unidade com o tempo medido no CI (fator 2 e piso de 2 s), além das chaves; sem amostra, avisa e confere só as chaves. Usa só a API de leitura já usada pelo gerador, sem token novo. `tests/test_pesos_do_ci.py` 32 passam.
- `bin/` (forge-check, forge-copia, forge-fechar, forge-mutante, forge-atualizar, forge-testes e apoios): ferramentas locais e de conferência; nenhuma escreve na `main`, publica release ou muda proteção de branch.

## Checks exigidos e promoção
- Nenhum check exigido novo, renomeado ou removido; nenhum job saiu do agregador. `bateria (pareceres)`, `bateria` e `catraca` seguem esperando parecer ou rótulo, como antes.
- Sem custo novo (`R-CUSTO`): nenhum runner, cache ou artefato novo; as pernas e o tempo da suíte seguem como no CI atual (o caminho mais longo é a parte 8, 8m27s).
- Promoção: `develop` para `homolog` pelo `tech-lead` com tudo verde; `homolog` para `main` só por PR mesclado pelo dono (`R-MAIN`). Nada na leva escreve na `main`. Versão `0.49.2` em `plugin.json` bate com a entrada do `CHANGELOG.md`.
- Ferramenta ausente: `actionlint` não está instalado nesta estação. Os dois workflows tocados mudam só o pino; o parecer do PR 1286 e o CI verde cobrem. Achado de estação, não da leva.

## Achados
- A1 (recomendado) .github/workflows/ci.yml:412 · `actionlint` ausente na estação do revisor; rodar `scripts/preparar-estacao.sh` para a próxima revisão de workflow.
