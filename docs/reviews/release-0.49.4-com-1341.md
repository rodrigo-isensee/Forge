---
tipo: review
contrato: 1
pedido: release-0.49.4
branch: melhoria/release-0.49.4-com-1341
commit: 8b22f65d8245d8304e20ab737042716a98b95e14
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: release-0.49.4 (com o #1341)

Etapa E3.3: review do PR 1344 no head 8b22f65d, um commit sobre a `develop` 272ca1f1 (base de merge igual ao topo de `origin/develop`). Sem suíte local (roda no CI, `R-REVIEW`); rodei só o `bin/forge-changelog conferir`, como o brief pede.

- ci: 8b22f65d8245d8304e20ab737042716a98b95e14 verde

## CI
`gh pr checks 1344` no head 8b22f65d (PR `OPEN`): 21 checks `pass`, 5 pulados (os de push na `develop`) e só `bateria (espera parecer)` pendente, que depende deste parecer.

## Conferido
- Diff (`git diff origin/develop...8b22f65d`): 2 arquivos, `CHANGELOG.md` (+1) e `changelog.d/v049-pendentes-hooks.md` apagado (−2). Nada mais muda.
- O #1341 está `MERGED` na `develop` (merge 527dfbd0); o fragmento apagado era dele.
- A linha nova (`CHANGELOG.md:26`) é, byte a byte, a linha `- ` do fragmento apagado, e entra em `### Corrigido`, o cabeçalho do fragmento.
- A seção `[0.49.4] - 2026-12-08` passa a 16 linhas `- ` (eram 15 no parecer `release-0.49.4`); `[Não publicado]` segue vazia; `changelog.d/` fica só com o `README.md`.
- Versão: `.claude-plugin/plugin.json` sem mudança (0.49.4), como o brief pede.
- `bin/forge-changelog conferir --base origin/develop`: "ok: fechamento de 1 fragmento(s), linhas no CHANGELOG", rc=0.
- Commit: Conventional Commits em português, `chore(release)`, um comportamento só.

## Parecer
Aprovado. O commit faz só o que o E3.3 pede: junta o fragmento do #1341 à seção 0.49.4 com o texto igual e apaga o fragmento, sem mudar a versão.
