---
tipo: review
contrato: 1
pedido: release-0.49.7
branch: melhoria/v049-release-0497b
commit: 518092b0f86d2e1a3e4f60a15d1448ab36761e3a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: release-0.49.7

Etapa E2.8: revalidação no head 518092b0 do PR #1426 (`melhoria/v049-release-0497b` para `develop`), só o delta desde o parecer reprovado no 9b6240be (E2.1, H3). Sem suíte nem mutação locais (a suíte roda no CI, `R-REVIEW`).

- ci: 518092b0f86d2e1a3e4f60a15d1448ab36761e3a verde

## CI
`gh pr checks 1426` no 518092b0 (run 49060623271, `headSha` 518092b0, `completed success`): as 10 partes da suíte, `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `instalação (python 3.14)`, `teto de pulados`, `árvore já provada na develop` e `catraca (conferência)` em `pass`; os jobs de push na `develop` em `skipping`; só `bateria (espera parecer)` pendente, que espera o parecer.

## Delta lido
`forge-check parecer delta docs/reviews/release-0.49.7.md`, intervalo 9b6240be..518092b0, no domínio só `CHANGELOG.md` e `changelog.d/v049-ritmo-aviso-limite.md`:
- `CHANGELOG.md`: a linha do fragmento do #1424 (v049 E1.1696, `forge ritmo` com o limite da conta) entra em `### Adicionado` da `[0.49.7]`, com o texto idêntico ao do fragmento; a seção passa a 21 linhas de item; `[Não publicado]` segue vazio.
- `changelog.d/v049-ritmo-aviso-limite.md`: apagado; em `changelog.d/` sobra só o `README.md`.
- Ferramentas no 518092b0: `bin/forge-changelog conferir-release` ("ok: changelog.d/ sem fragmentos pendentes", rc=0); `scripts/conferir-release.py --base origin/main` ("versão base: 0.49.6 | versão da release: 0.49.7", rc=0); `bin/forge-changelog conferir --base origin/main` ("versão do PR: 0.49.7", rc=0); `git diff --check 9b6240be 518092b0` limpo.

O A1 da rodada anterior está resolvido: o fragmento do #1424 está na `[0.49.7]` e o conferir-release não falha mais. O A2 (recomendado, espaço no fim da linha em `docs/avaliacoes/auditoria-testes-2611.md:22`) virou cartão nas ideias, fora deste parecer.

## Parecer
Aprovado no 518092b0. O delta faz só o que o A1 pedia (fragmento do #1424 na `[0.49.7]`, 21 itens, fragmento apagado), as três conferências de release passam e o CI do head está verde fora o check que espera o parecer.
