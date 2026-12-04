---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r1-adr-vigente
commit: 6e0a0f54edead3d1dc34e62e2050ba1b8d4fa995
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.261, PR 1190, R1 do G2: ADR 0019 vigente), revalidação

Segunda rodada, só no delta (H3, R-REVIEW). A 1.ª rodada (E1.255, `commit: 7819d4ac`) reprovou por A1 (bloqueante, índice) e deixou A2 (recomendado, frases de condição). A volta é a E1.258 (`6e0a0f54`). Instância diferente da autora.

- delta lido: `forge-check parecer delta docs/reviews/v049-g2-r1-adr-vigente.md` = `revalida: sim (este parecer barrou: o último parecer não é aprovado)`, intervalo `7819d4ac..6e0a0f54`, no domínio só `docs/adr/0019-parecer-como-status.md` e `docs/adr/README.md`; entre eles, `94b07bbd`, `e381694c` e `89e0cdf9` são pareceres (`docs/qa/`, `docs/reviews/`, `docs/security/`). O delta de código é `89e0cdf9..6e0a0f54`: um commit, os dois arquivos, +3 −3.

## CI
- ci: 6e0a0f54edead3d1dc34e62e2050ba1b8d4fa995 verde

`gh pr checks 1190` com o head do PR em `6e0a0f54` (`headRefOid`): suíte 1/10 a 10/10, instalação, `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `bateria (suíte verde, falta parecer)`, teto de pulados, árvore já provada, `catraca` e `catraca (conferência)` em pass; só `bateria (espera parecer)` pendente, que espera o parecer (PARECER-LE-O-CI). A suíte inteira não foi rodada aqui.

## Leitura do delta
- **A1 fechado.** `docs/adr/README.md:28` passa de "(proposta; cada ponto vale a partir do item do corte G2.1 a G2.9; D3 do desenho com o dono)" a "(vigente desde 2026-12-04; cada ponto vale a partir do PR do corte que traz o código)", na seção `## Vigentes`; bate com a linha Estado da ADR e mantém que nada se adianta antes do código.
- **A2 fechado.** Linha 3 da ADR: "esta ADR passa a `vigente` só depois dele" virou "pela proposta, esta ADR passaria a `vigente` só depois dele (condição cumprida, acima)". Linha 102 (Emenda S1): "Passa a `vigente` junto com a ADR, só depois do parecer..." virou "Pela proposta, passaria a `vigente` ...; condição cumprida, acima". As duas leem agora como registro da proposta, sem condição pendente.
- **Nada fora do pedido.** O delta só reescreve essas três frases; o resto das linhas Estado (E1.18, `7b94372d`, seção 9 do modelo de ameaças, "vigente não adianta nenhum ponto") fica igual ao aprovado na leitura da 1.ª rodada.
- **Commit.** `docs(adr): índice dá a ADR 0019 como vigente e condição vira registro (v049 E1.258)`: Conventional Commits em português, um commit coerente.

## Parecer
Aprovado. O delta `89e0cdf9..6e0a0f54` fecha o A1 (índice `docs/adr/README.md:28` dá a ADR 0019 como vigente) e o A2 (as frases de condição viram registro da proposta), sem mudança fora dele; CI do head `6e0a0f54` verde fora o check que espera o parecer.
