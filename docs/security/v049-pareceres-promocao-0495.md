---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-promocao-0495
commit: cfb42335a01f7768d9b3014b7351e25a873109e9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: pareceres da promoção da 0.49.5 para a develop (PR 1374, E1.1247)

- ci: cfb42335a01f7768d9b3014b7351e25a873109e9 verde

Gatilhos: nenhum no diff (só pareceres em `docs/`); os gatilhos da leva promovida ficaram no parecer `docs/security/promocao-0.49.5.md` e no de cada item.

## Conferência
- Head revisado `cfb42335` = `origin/promocao/0.49.5` (`git diff --stat` vazio entre os dois); merge-base com a develop em `ac420853` (ancestral de `origin/develop`).
- `git diff --name-status origin/develop cfb42335`: só 4 `A` (`docs/devops/`, `docs/qa/`, `docs/reviews/` e `docs/security/promocao-0.49.5.md`), 130 inserções; nada fora de `docs/`. Os 7 commits de `origin/develop..cfb42335` tocam só esses 4 arquivos.
- Vereditos: os 4 com `parecer: aprovado` e `commit: ac420853`, idênticos aos da `promocao/0.49.5` (mesma árvore); nenhum veredito reescrito. O de segurança é o da E1.1239, sem mudança.
- Segredos: busca no diff por padrões de token, chave privada e senha sem ocorrência; `gitleaks` não está no PATH (lacuna registrada).
- CI do PR 1374 em `cfb42335` (run 48441733103, `pull_request` da branch): `success`. As falhas `bateria` e `bateria (passos)` (`Nada pula degrau`) no mesmo sha são do run do PR 1372 (`promocao/0.49.5` -> `homolog`, run 48440668397), exatamente o que este PR destrava.
- O head atual do PR (`441493f4`) só soma os pareceres de review e QA deste PR sobre `cfb42335`.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: git e gh (leitura).

## Parecer
Aprovado no head cfb42335: o diff contra a develop é só os 4 pareceres aprovados da promoção da 0.49.5, sem código e sem veredito alterado.
