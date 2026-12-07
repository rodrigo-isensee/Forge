---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: dependabot/github_actions/develop/actions/setup-node-7.2.0
commit: a4e6735c7e506bd5ca8ce2a529a8e655967cd742
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-07
---
# Parecer de devops: v049, PR 1286 (Dependabot, actions/setup-node 4.4.0 para 7.2.0) (E1.805)

Gatilho: mudança em `.github/workflows/ci.yml` e `diario.yml`. Veredito: aprovado no head a4e6735c.

- ci: os checks do PR no head estão verdes (bateria, catraca, suíte em 10 partes, job py3.14, teto de pulados); os de push na `develop` ficam pulados, como esperado em PR.

## Achados
- A1 (recomendado) .github/workflows/ci.yml:412 · o corpo do PR do robô não traz a seção "Sem teste"; o tech-lead registra a decisão fora do PR do robô, que não se edita (skill ci-cd).

## Detalhes
- Mudança: 3 passos `actions/setup-node` em 2 arquivos (ci.yml:412, job py3.14; ci.yml:535, job da suíte; diario.yml:77). Só o pino e o comentário mudam: `49933ea5...` (v4.4.0) para `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0`. O SHA confere com a tag `v7.2.0` do repositório da action (`gh api .../git/ref/tags/v7.2.0`, tipo commit). Pino por SHA com tag em comentário: item 2 da checklist cumprido. `permissions`, `concurrency`, `timeout` e demais passos intactos.
- Entradas: os três passos usam só `node-version: "24"`. Sem `cache`, `registry-url`, `node-version-file`, `check-latest` nem token; não há `package.json` versionado. Efeito por versão:
  - v5: runtime da action passa a `node24` (exige runner >= 2.327.1; `runs-on: ubuntu-26.04` hospedado atende; o `action.yml` do SHA confirma `using: node24`) e cache automático quando há `packageManager` no `package.json` (não há; irrelevante).
  - v6: o cache automático fica limitado ao npm; sem efeito aqui.
  - v7.0: ESM, remove o export fictício de `NODE_AUTH_TOKEN` (não usado, sem `registry-url`), novos outputs de cache. v7.1: `mise.toml`, caminho absoluto em `node-version-file`, validação de versão com nova tentativa do manifesto. v7.2: menos chamadas à API do GitHub pelo manifesto, aliases sem pré-lançamento, `allow-alpha`. Nada disso muda o `node-version: "24"` explícito: o Node instalado segue sendo o 24.
- Efeito nos jobs: o Node 24 continua servindo o `npm` que põe o Claude Code CLI pinado (2.1.296). Se algo quebrasse, os jobs com o passo (py3.14, suíte, diário) falhariam neste PR; os do PR passaram.
- Segurança: sem `pull_request_target`, sem interpolação de entrada não confiável, sem segredo nem permissão novos; ação oficial `actions/`.
- Falta para o merge (não faço): rótulo `afrouxa-regra` do dono, se a catraca pedir pelo arquivo protegido (não pedido nem aplicado aqui); conferência da entrega do head a4e6735c e merge pelo tech-lead com tudo verde; seção "Sem teste" conforme A1.
- Ferramentas: `actionlint` e `zizmor` ausentes nesta estação (achado de ambiente; quem instala é `scripts/preparar-estacao.sh`); a mudança é só troca de ref, sem sintaxe nova.

## Custo e rollback
Zero minutos novos e nenhum recurso pago (`R-CUSTO`). Rollback: reverter o commit (volta ao pino 4.4.0).
