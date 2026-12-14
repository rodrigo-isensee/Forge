---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.7
branch: melhoria/v049-release-0497b
commit: 518092b0f86d2e1a3e4f60a15d1448ab36761e3a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: release-0.49.7 (E2.10, volta por delta)

Revalidação da leva da 0.49.7 no head 518092b0 do PR 1426. A rodada anterior (E2.4, `commit: 9b6240be`, aprovada sem achados) fica no git; aqui só o delta.

Gatilhos: hooks, controle de portão, script do atalho, leitura de anotação do CI, afrouxamentos rotulados (todos da leva, lidos na E2.4; nenhum tocado no delta).

## Delta lido
- `forge-check parecer delta docs/security/release-0.49.7.md`: intervalo `9b6240be..518092b0`, fora do domínio só `CHANGELOG.md` e `changelog.d/v049-ritmo-aviso-limite.md`; "delta: nenhum arquivo do domínio mudou".
- `git diff --stat 9b6240be 518092b0`: além dos dois acima, só os quatro pareceres da E2.1 a E2.4 (`docs/devops`, `docs/qa`, `docs/reviews`, `docs/security`). Nada em `bin/`, `hooks/`, `scripts/`, `.githooks/`, `.github/` nem `tests/`.
- 518092b0 acrescenta uma linha ao `[0.49.7]` do CHANGELOG (o item do PR 1424, `forge ritmo` com o limite da conta) e apaga o fragmento correspondente; texto de documentação, sem valor de credencial nem token real (varrido pelas formas de chave).

## Achados anteriores
Nenhum na E2.4; nada a reabrir.

## Riscos aceitos e ferramentas
Sem risco aceito novo; os três afrouxamentos da leva seguem com o aceite do dono citado na E2.4. Ferramentas: git e gh (leitura). A ferramenta de segredos não está no PATH (lacuna; o passo Segredo do CI cobre).

## Parecer
Aprovado: o delta desde a E2.4 é só documentação e pareceres, fora do domínio de segurança; o parecer da leva vale no head. CI do PR 1426 no 518092b0 (run 49060623271, `completed`/`success`): suíte 10/10, instalação, catraca e baterias verdes; só `bateria (espera parecer)` pendente, à espera deste parecer.
- ci: 518092b0f86d2e1a3e4f60a15d1448ab36761e3a verde
