---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.4
branch: melhoria/release-0.49.4-com-1341
commit: 8b22f65d8245d8304e20ab737042716a98b95e14
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: release-0.49.4 (com o #1341)

Etapa E3.5: segurança do PR 1344 no head 8b22f65d, um commit sobre a `develop` 272ca1f1. Sem suíte local (roda no CI, `R-SEGURANCA`); rodei só o `bin/forge-changelog conferir`, como o brief pede.

- ci: 8b22f65d8245d8304e20ab737042716a98b95e14 verde

## Gatilhos
Gatilhos: nenhum (só `CHANGELOG.md` e a remoção de um fragmento de `changelog.d/`; o código do #1341 já passou pelo parecer de segurança próprio antes do merge na `develop`).

## Conferido
- Diff `origin/develop...8b22f65d`: 2 arquivos, `CHANGELOG.md` (+1) e `changelog.d/v049-pendentes-hooks.md` (apagado, -2). Nenhum código, hook, workflow, script ou `.claude-plugin/plugin.json` tocado; a versão segue 0.49.4.
- A linha nova é `CHANGELOG.md:26`, dentro de `### Corrigido` da seção `[0.49.4]`, que fica com 16 itens; texto idêntico, byte a byte, ao item do fragmento apagado (mesmo `### Corrigido`), sem caractere de controle nem link.
- `changelog.d/` fica só com o `README.md`; `bin/forge-changelog conferir --base origin/develop` no head: rc=0 ("ok: fechamento de 1 fragmento(s), linhas no CHANGELOG").
- CI no 8b22f65d (`gh run list --commit`): CI 48197683484, Catraca 48197683317 e Obsoletas 48197683329 concluídos com `success`; todos os jobs `success` ou pulados (os de push na `develop`).
- Superfície de ataque: nenhuma nova. Texto de changelog não é executado nem interpretado por hook; sem segredo no diff (conferência visual das 3 linhas).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: git, `gh`, `bin/forge-changelog`. Varredor de segredos ausente no PATH (lacuna; diff de 3 linhas lido à mão).
