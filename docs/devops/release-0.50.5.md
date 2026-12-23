---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5
commit: 7658e3532c3a11817e356e775a8e8deeb465ffab
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-23
---
# Review de devops: release-0.50.5

## Achados
- A1 (recomendado) templates/projeto/.claude/settings.json:39 · projeto novo na 0.50.5 não recebe as duas entradas do denyWrite e, com .forge/versao 0.50.5, não roda a migração; falta o dono aplicar v049-trecho-deny-write.patch, com nova migração para quem nascer antes.
- A2 (recomendado) bin/forge-changelog:40 · CAMINHOS_DE_GUARDA não tem migrations/ nem scripts/: release que só endurece por migração ou atalho poderia sair marcada sem guarda. Incluir antes de algum leitor usar a marca.
- A3 (recomendado) .github/workflows/release.yml:87 · o ruleset de tags cobre só refs/tags/v*; a ref sem-guarda/* pode ser criada, movida ou apagada por quem tem escrita. Propor ao dono estender o ruleset antes de algum leitor usar a marca.
- A4 (recomendado) .github/workflows/release.yml:1 · actionlint e zizmor ausentes na estação; o workflow mudou e só teve a validação de YAML e a leitura. Instalar por scripts/preparar-estacao.sh.

## Detalhes
Aprovado. Achados A1 a A4 sem mudança, com o mesmo número e texto. Lido só o delta de 0945e1b5 a 7658e353 (PRs 1666 e 1670 e os dois fragmentos anexados); o resto do julgamento anterior segue valendo.

- ci: 7658e3532c3a11817e356e775a8e8deeb465ffab verde

Lido por `gh pr checks 1667`: suíte 3.12 partes 1 a 10, teto de pulados, mutação (lista e specs do diff), instalação de ponta a ponta, bateria (pareceres, passos, python 3.14, verificações longas), árvore já provada, `catraca` e `catraca (conferência)`: todos pass. Só `bateria (espera parecer)` pendente. Os `skipping` são jobs de push na develop e a cobertura informativa.

### Delta
- Produção: só `bin/forge-check`. PR 1666: `entrega --pedido` só grava a linha de entrega conferida com o head na ponta da branch lida no origin. PR 1670: erro ao ler um cache de versão, o marcador ou o git do projeto não derruba a prova de atraso da VD-3.
- Pipeline, release e promoção para a homolog: nada muda. O delta não toca `.github/`, `.githooks/`, `hooks/`, `scripts/`, `migrations/`, `templates/`, `docs/regras/`, `tests/config.json`, `tests/catraca.py`, `Dockerfile*` ou `compose*`, e `.github/` não cita a gravação da entrega nem o cache da VD-3. Contra `origin/main`, o único workflow do diff segue sendo o `release.yml`.
- Versão 0.50.5 em `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json`; seção 0.50.5 do `CHANGELOG.md` com 34 entradas; `changelog.d/` só com o README; 32 PRs mesclados na primeira linha de `origin/main..origin/develop`, os mesmos do corpo do PR 1667. `origin/develop` em 6de47809, a base da marca.
- Publicação e volta: sem mudança. A volta à 0.50.4 segue por versão nova que reverte, sem migração de dado.

### Catraca
A corrida de fila que deixou o `catraca` vermelho no head anterior não se repetiu: verde em 7658e353.

afrouxamento real: não

Os PRs 1666 e 1670 não afrouxam contra a 0.50.4: o primeiro soma uma recusa e o segundo devolve o bloqueio da VD-3. A pendência do `denyWrite` do projeto novo (A1) segue recomendada e está declarada em "Pendência declarada" no corpo do PR 1667.

### Para o `tech-lead`
O PR 1667 está em rascunho; tirá-lo do rascunho é passo dele antes do merge.
