---
tipo: revisao-devops
contrato: 1
pedido: release-0.48.5
branch: melhoria/v048-marca-0485
commit: c8f1c8a9142cee9106076055c75e647289397a67
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-01
---
# Review de devops: release-0.48.5 (marca, PR 1091, e leva contra a main)

- ci: c8f1c8a9142cee9106076055c75e647289397a67 verde

## Achados
- A1 (recomendado) scripts/preparar-estacao.sh:1 · actionlint e zizmor ausentes na estação deste review (só shellcheck presente): o ci.yml alterado não passou por eles aqui. Conferir que o CI ou a estação os rodam.

## Detalhes
Aprovado, sem bloqueante. Clone próprio, head remoto 0eca60a5 (igual ao local); leva = `origin/main..0eca60a5` (227 commits, 178 arquivos). O brief cita Revisar-sha 0b15211; o head atual do PR é 0eca60a5 e é ele que este parecer cobre.

- Escopo de devops da leva: só `.github/workflows/ci.yml` (+15/-1). Sem Dockerfile, compose, IaC nem `.devcontainer` na leva; `espera.yml` já está na main (0.48.4) e não mudou.
- Mudança do ci.yml (E14.839): o job da bateria grava a árvore do merge de teste (`git rev-parse 'HEAD^{tree}'`, só em `pull_request`) e um passo final de nome `árvore testada <árvore>` a sela; o push na develop lê o selo em `scripts/arvore-testada.py --do-pr` e reaproveita a suíte só se a árvore e o job `bateria` verde baterem. Selo ausente ou outra árvore: a suíte roda inteira (falha fechada). O passo fica num job existente e fora do `needs` do agregador do check exigido.
- Segurança do workflow: sem permissão nova, sem segredo novo, sem ação de terceiros nova; o valor no `name:` é saída de `git rev-parse` (hex), não entrada controlada pelo autor; o passo usa `env:` e escreve só em `GITHUB_STEP_SUMMARY` e `GITHUB_OUTPUT`. Nada de `${{ }}` de entrada não confiável em `run:`. `pull_request`, nunca `pull_request_target`.
- `R-MAIN`, `R-VERIFY`, `R-CUSTO`: nada escreve na `main`, sem `continue-on-error`, `[skip ci]` ou check desligado; sem serviço pago; artefato `base-*` segue com 7 dias de retenção.
- Marca: `plugin.json` 0.48.5 e `CHANGELOG.md` com `## [0.48.5] - 2026-12-01`; `changelog.d/` só com o README. Versão e CHANGELOG batem.
- CI do head (`gh pr checks 1091`, run 46585578169, headSha 0eca60a5, `success`): bateria, bateria (pareceres), bateria (passos), python 3.14, verificações longas, suíte em 5 partes (6m30s a 9m20s), teto de pulados, instalação, catraca e árvore já provada, todos `pass`. Pendentes só `catraca (conferência)` e `espera em andamento (Catraca)`, que esperam parecer e rótulo; skipping só os jobs de push na develop, por desenho.

## Custo e rollback
Repositório público: minutos de Actions sem custo, sem serviço pago novo (`R-CUSTO`). Volta: reverter o commit da marca e a mudança do `ci.yml` (sem migração; o artefato expira em 7 dias).

## Revalidação pelo delta (E2.11)
Intervalo `0b1521197f3a..8a78d8d0d45f` (merge da develop com #1087, #1088, #1089 e #1090, mais os fragmentos anexados à seção 0.48.5 do `CHANGELOG.md`). `forge-check parecer delta`: nenhum arquivo do domínio de devops mudou (só `CHANGELOG.md`, fora do domínio); `git diff --stat` em `.github/` vazio, sem Dockerfile, compose, IaC nem ambiente. Nenhuma regra afrouxada nova na leva. CI do head 8a78d8d0 (run 46594907465, `success`): todos os checks verdes, fora os que esperam parecer e rótulo. O parecer segue valendo.

## Revalidação pelo delta (E2.15)
Intervalo `8a78d8d0d45f..c8f1c8a9142c` (merge da develop com #1067, #1085, #1092 e #1093, mais os fragmentos anexados à seção 0.48.5 do `CHANGELOG.md`). `forge-check parecer delta`: nenhum arquivo do domínio mudou fora do que veio da base; só `CHANGELOG.md`, fora do domínio. O `.github/workflows/ci.yml` mudou pelo #1085 (suíte de 5 para 10 partes), que veio da develop e tem parecer de devops próprio; não foi relido. A tabela de regras afrouxadas do corpo do PR 1091 tem os 10 rótulos (#1060, #1063, #1070, #1071, #1072, #1076, #1082, #1086, #1085, #1092). CI do head c8f1c8a9 (run 46609614508, `success`): todos os checks verdes, fora `bateria (espera parecer)`, que espera o parecer. O parecer segue valendo.
