# 0021 - Marca `sem-guarda/vX.Y.Z`: a release que não endurece nada

Estado: proposta. Data: 2026-12-22.
Propósito: registrar a convenção da ref que diz ao cliente que uma release pequena não precisa travar a sessão em curso, e quem a escreve (pedido v049, cartão FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO, corte PR-1c2). Público: quem mantém o Forge, o `tech-lead`, o `security-engineer` e o `devops-engineer`. Revisão: 2027-01-22.

## Contexto
Hoje toda versão nova do Forge pede que a sessão aberta seja reiniciada. Uma correção que não toca nenhum caminho de guarda (hooks, `bin/`, regras) não endurece nada, e travar a sessão por ela custa tempo sem ganho. O cliente precisa de um sinal que o agente da sessão não consiga forjar. O desenho de 21/12 (`docs/kanban/desenho-versao-patch-2112.md`, seção 2, D2) e o modelo de ameaças (`docs/security/ameacas/v049-versao-patch-v2.md`, V1.1a, V1.1g, V1.1h) mostram que uma linha escrita à mão na seção do changelog entra por fragmento (continuação indentada) e por `[Não publicado]`.

## Decisão
1. **A ref.** A release `vX.Y.Z` marcada como sem guarda ganha a ref `refs/tags/sem-guarda/vX.Y.Z`, no mesmo sha da tag `vX.Y.Z`. A leitura da marca (`bin/forge_versoes.py`) exige nome idêntico ao da tag `v`.
2. **Escritor único.** A linha `Guarda: não`, logo depois do cabeçalho `## [X.Y.Z]`, só sai de `forge-changelog release <versão> <data> --sem-guarda`; fragmento, `[Não publicado]` e `--anexar` a recusam.
3. **Lista de caminhos de guarda.** Uma constante só, em `bin/forge-changelog`: `bin/`, `hooks/`, `tests/config.json`, `docs/regras/`, `.github/workflows/`, `templates/projeto/.claude/`, `scripts/`, `.githooks/`, `migrations/`, `stacks/`, `templates/projeto/.githooks/`, `.github/rulesets/`, `.github/pareceres-lista-fechada.json`, `templates/projeto/.github/workflows/`, `templates/projeto/.devcontainer/` e, só o arquivo, `tests/catraca.py`, `tests/neutralidade.py`, `.claude/settings.json`, `.github/dependabot.yml`, `.github/CODEOWNERS` e `templates/projeto/.forge/config.json`. Link no lugar de uma pasta desses caminhos também conta. A release marcada não pode tocá-los desde a tag anterior (`forge-changelog sem-guarda-cabe <tag-anterior> <sha>`, rc 0 ou 1).
4. **Publicação.** O job `release` de `release.yml` cria a ref depois do `gh release create` com rc 0, só com as quatro condições juntas: primeira linha não vazia de `notas.md` exatamente `Guarda: não` (byte a byte, sem `strip`); versão que casa com `^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$`; `sem-guarda-cabe` com rc 0; e `POST .../git/refs`, nunca `PATCH`. Marca que já existe deixa o job vermelho. `permissions` fica como está.
5. **Resíduo (D2).** Uma release que só toca `agents/`, `skills/` ou `docs/` fora de `regras/` pode sair marcada por quem roda a `release`; o dono vê a linha no PR `homolog` → `main`. Marca criada à mão por quem tem escrita (V1.1h) depende da regra de tag do dono e fica como risco aceito até lá. Esta ADR não afrouxa regra nem mexe nas regras com ID.

## Alternativas
- **Chave no `plugin.json` da tag, lida no Stop (recusada).** Quem faz o PR escolhe a chave e o cliente a lê da própria árvore do agente; nada separa o autor da marca de quem ela afrouxa, e a conferência de caminhos não teria onde morar.
- **Marca como texto livre da seção do changelog (recusada).** É a leitura de 20/12: entra por continuação de fragmento e por `antigas`, e o `release.yml` a casaria com `grep` ou `strip` (V1.1a). Sem escritor único, qualquer PR injeta a linha.

## Consequências
Melhora: a correção pequena chega sem travar a sessão, e o sinal vem de ferramenta, não de texto. Piora: um passo a mais no job `release` e uma constante de caminhos para manter. Fica a manter: a lista de caminhos de guarda (só cresce).

## Por que o existente não basta
O existente é a linha humana na seção do changelog e o `exit 0` de tag existente no `release.yml`. Pela leitura de `bin/forge-changelog` e do workflow, a linha entra por fragmento e por `[Não publicado]`, e nada no workflow sabe o que a release tocou. A evidência é de leitura; o PR-1c1 anexou a execução das recusas.

## Critério de reversão
Três releases seguidas sem toque em caminho de guarda em que o tech-lead não usa `--sem-guarda`, e uma sessão de projeto trava por correção que não endurece nada; nesse caso volta-se ao dono uma marca derivada só do diff.

## Leituras
| Data | Medida | Veredito (manter, ajustar, reverter) |
|---|---|---|
| 2027-01-22 | releases marcadas × releases que tocaram caminho de guarda | pendente |
