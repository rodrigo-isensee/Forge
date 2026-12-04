---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r1-adr-vigente
commit: 7819d4ac2bd37f85da7b9634535fb02dade46b0a
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.255, PR 1190, R1 do G2: ADR 0019 vigente)

Primeira rodada. Diff `cc4aec78..7819d4ac`: um commit (`7819d4ac`, E1.254), dois arquivos: `docs/adr/0019-parecer-como-status.md` (+2 −2, as linhas Estado da ADR e da Emenda S1) e o fragmento `changelog.d/v049-g2-r1-adr-vigente.md` (novo). Sem código, sem guarda, sem mutante a declarar. Instância diferente da autora.

## CI
- ci: 7819d4ac2bd37f85da7b9634535fb02dade46b0a verde

`gh pr checks 1190` no head `7819d4ac` (o `headRefOid` do PR): suíte 1/10 a 10/10, instalação, `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)`, teto de pulados, árvore já provada e `catraca (conferência)` em pass; só `bateria (espera parecer)` pendente, que espera o parecer (PARECER-LE-O-CI). A suíte inteira não foi rodada aqui.

## Leitura
- **Condição de vigência cumprida.** `7b94372d` (E1.18) é ancestral da base `cc4aec78`; traz `docs/security/v049-g2-s1-adr.md` com `parecer: aprovado` do `security-engineer` e o modelo `docs/security/ameacas/g2-parecer-status.md` com a seção 9 (9.1 M9.3, 9.2 M9.2, 9.3 M20.2). As duas linhas Estado citam esse commit, esse parecer e essa seção, e batem com o que o texto da ADR exigia ("passa a `vigente` só depois dele").
- **Nada se adianta.** As duas linhas mantêm que cada ponto vale só a partir do PR do corte que traz o código; o pedido de vigência não libera comportamento. Correto.
- **Índice desatualizado.** `docs/adr/README.md:28` segue com "(proposta; cada ponto vale a partir do item do corte G2.1 a G2.9; ...)". No índice, ADR em vigor não leva marca (0012, por exemplo) e a ADR aceita diz o estado (0018). Mesclado assim, o índice contradiz a ADR. A definição de pronto pede a documentação afetada na mesma entrega; o índice é a primeira leitura de quem procura o estado de uma ADR. Precisa vir neste PR (A1).
- **Texto antigo retido.** As frases "esta ADR passa a `vigente` só depois dele" (linha 3) e "Passa a `vigente` junto com a ADR, só depois do parecer..." (linha 102) ficaram depois do "vigente desde"; lidas hoje, parecem condição pendente. Não bloqueia (A2).
- **Fragmento.** `changelog.d/v049-g2-r1-adr-vigente.md` com `### Alterado`, nome pela branch sem prefixo, sem editar o `CHANGELOG.md`. Correto.
- **Commit.** Conventional Commits em português, um commit coerente.

## Achados
- A1 (bloqueante) docs/adr/README.md:28 · o índice ainda dá a ADR 0019 como "(proposta; ...)" enquanto o PR a faz vigente; mesclado, índice e ADR se contradizem. Troque o parêntese por "vigente desde 2026-12-04; cada ponto vale a partir do PR do corte que traz o código" neste PR (definição de pronto).
- A2 (recomendado) docs/adr/0019-parecer-como-status.md:102 · "Passa a vigente junto com a ADR, só depois do parecer..." (e o par na linha 3) segue após "vigente desde" e lê como condição pendente; marque-as como registro da proposta ou tire a frase repetida.

## Parecer
Reprovado. As linhas Estado da ADR 0019 e da Emenda S1 batem com a condição cumprida (E1.18, `7b94372d`, seção 9 do modelo de ameaças), mas o índice `docs/adr/README.md:28` precisa sair de "proposta" neste mesmo PR (A1): uma linha, volta ao autor. A2 é recomendação, sem devolver.
