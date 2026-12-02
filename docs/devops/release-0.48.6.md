---
tipo: revisao-devops
contrato: 1
pedido: release-0.48.6
branch: melhoria/v048-marca-0486
commit: effbe75d29bb8ba98279fafc4902830b759f2b82
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-01
---
# Review de devops: release-0.48.6

- ci: effbe75d29bb8ba98279fafc4902830b759f2b82 verde

## Achados
- A1 (recomendado) .github/workflows/ci.yml:1 · `actionlint` e `zizmor` ausentes na estação (só `shellcheck` presente); o workflow do modelo não foi lintado por eles. Instalar por `scripts/preparar-estacao.sh`.

## Detalhes
Aprovado. Escopo: a marca da 0.48.6 (PR 1118, head effbe75d) e a leva `origin/main..head` (21 itens, 168 arquivos). Pelo diff, o que toca CI, hooks e modelos de projeto é: `templates/projeto/.github/workflows/ci.yml`, `templates/projeto/.github/pull_request_template.md`, `stacks/<stack>/pronto.md` (duas stacks), `templates/projeto/docs/devops/{rollback.md,rollback.passos,uso.md}`, `hooks/agentes.py` e `hooks/conformidade.py`. O `.github/` do próprio Forge e o `.githooks/` não mudam na leva (diff vazio).

**CI (PR 1118, `gh pr checks`):** todos os checks do sha effbe75d concluídos e verdes (suíte 10 partes, bateria passos/pareceres/verificações longas, py 3.14, instalação, teto de pulados, catraca, catraca conferência, espera em andamento). Pendente só `bateria (espera parecer)`, que aguarda este parecer. Os "skipping" são os jobs de push na develop.

**Preview por PR (templates/projeto/.github/workflows/ci.yml:72-97, E14.1160).** Conforme a skill `ci-cd`:
- Desligado por padrão: só roda com a variável `PREVIEW_PASTA`, só em `pull_request` e só do próprio repositório (`head.repo.full_name == github.repository`), nunca de fork. Sem `pull_request_target`.
- Sem injeção: `PASTA` e `LIMITE_MB` entram por `env`, nunca interpolados no `run`; `LIMITE_MB` validado como número; `du` com `--` antes da pasta. `${{ vars.PREVIEW_PASTA }}` aparece só em `path:` e em `if:`, ambos fora de shell.
- Custo (`R-CUSTO`): teto de 100 MB por padrão, `retention-days: 2`, `if-no-files-found: error`; dentro da franquia gratuita.
- Ação fixada por SHA com a tag em comentário, o mesmo SHA do `upload-artifact` já usado em `.github/workflows/ci.yml`. `permissions: contents: read` no topo; o job herda, sem escrita. Nada escreve na `main`.
- Observação: `du -sLm --apparent-size` é GNU, e vale em `ubuntu-latest`; em runner próprio não GNU o passo falha fechado, não passa sem medir.

**Pronto rápido das stacks (E14.1071 e E14.1161).** Falha fechada: o primeiro `git diff` sob `set -e` barra quando a lista não sai; sem merge-base, a árvore vazia faz a lista ser o repositório inteiro (nunca confere menos); arquivo apagado ou lista vazia confere o projeto inteiro; a ferramenta nunca roda sem arquivo (que conferiria a pasta toda); `--line-prefix=./` evita nome que começa com `-` virar opção; o verificador de tipos fica por último para dar o código de saída. Na stack de script o `; true` fica depois de `set -e`, então falha do verificador de estilo ou do de tipos sai antes e não é mascarada. Limite documentado: nome com espaço não é suportado, com saída em `pre-push.local`. Não é mudança de CI pago.

**Rollback e uso (modelos).** `rollback.md` e `rollback.passos` apontam para `scripts/pos-release` com alvo sempre explícito, sem valor de reserva; ensaio só em alvo descartável e rollback reimplanta o mesmo artefato da tag anterior ("Imutável e promovido"), com migração de volta escrita antes do deploy. O `pull_request_template.md` passa a cobrar "como desfazer". `uso.md` lista campos permitidos e proibidos (sem IP, id de usuário, sessão ou requisição); a mudança pede parecer de segurança, que é do `security-engineer`.

**Hooks (`hooks/agentes.py`, `hooks/conformidade.py`).** `caidos_por_tempo` isola cada registro com `try`, e o agente com notificação terminal não vira interrompido. A mensagem nova de objeto do `.git` só muda o texto da recusa e o reparo fica com o dono (`forge doutor`); o agente segue barrado, sem afrouxar o `R-CONFORMIDADE`.

**Regras afrouxadas (tabela do corpo do PR 1118 conferida).** O corpo lista 8 PRs com o rótulo `afrouxa-regra` (#1098, #1101, #1102, #1105, #1108, #1109, #1113, #1116), igual ao quadro dos 21 itens. Dois afrouxam de fato, por decisão do dono declarada: #1101 (catraca dispensa o rótulo para `hooks/conformidade.py` e `bin/forge_tamanho.py` com parecer de segurança que não afrouxa) e #1105 (sai "uma por vez" do invariante de `R-WIP`). Os outros seis declaram "sem afrouxamento real". Do ângulo de devops, nenhum toca `.github/` do Forge nem checks exigidos, e a tabela é coerente com o diff.

**Versão e release.** `plugin.json` e `dev/.claude-plugin/plugin.json` em 0.48.6 e o `CHANGELOG` com a seção 0.48.6; o CI de versão e `CHANGELOG` passou. O corpo do PR para a `main` traz a catraca em modo `rotulados` (é do `tech-lead`). Tempo e minutos do CI: o job mais longo foi `espera em andamento (CI)` (7m33s), a suíte em 10 partes ficou de 2m28s a 4m55s; o PR não aumenta a matriz.

**Ferramentas.** `shellcheck` presente; `actionlint` e `zizmor` ausentes (A1). Não rodei a suíte inteira (G3, o CI do head basta).
