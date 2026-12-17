---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-promover-frontmatter-leitor
commit: ea9e892edbececf3315fb1107ab85fa5320ba4be
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049 (E1.2450, PR 1540, revalidação da volta E1.2436)

## Parecer
Aprovado. Revalidação só do delta (H3, `R-REVIEW`): li `forge-check parecer delta docs/reviews/v049-promover-frontmatter-leitor.md`, intervalo c11f6ed64a5bee8d11b0af017f87673618835a27..0405c0f08621697aaf4cd0af0bb0e652f19f88f1, domínio código e testes: `bin/forge-testes`, `changelog.d/v049-promover-frontmatter-leitor.md`, `scripts/promover-homolog.py`, `tests/mutantes/v049-promover-frontmatter-leitor.json`, `tests/mutantes/v049-promover-frontmatter-leitor-2.json`, `tests/test_promover_homolog.py`. O commit 0405c0f0 depois do `commit:` só toca `docs/qa/`.

Os dois recomendados da 1.ª rodada estão resolvidos:
- A1 (regex copiada sem teste que prenda as fontes): a classe `LeitoresConcordam` em `tests/test_promover_homolog.py` carrega o `bin/forge-check` e o script e compara o veredito de `frontmatter_limpo` com `ler_frontmatter(...)[1] == []` em 12 formas (limpo, CRLF, linha em branco, lista boa e as duas malformadas, sem espaço, indentada, maiúscula, repetida, dígito no início, sem fechamento). Uma mudança de regra numa fonte só derruba o teste.
- A2 (lista malformada): `scripts/promover-homolog.py:110` passa a recusar valor com `[` sem `]` e o contrário, com o mesmo `strip` do forge-check.

O que a volta trouxe além disso (sonda S1 da segurança), lido no diff:
- `scripts/promover-homolog.py:102-103` corta as linhas só no LF, como o `ler_frontmatter`, e recusa a linha que o `splitlines` partiria (CR solto, FF, U+2028...). A divergência que sobra (por exemplo, CR antes do `---` fecha no forge-check e aqui é erro) vai no sentido mais estrito: o documento segue na conta e a promoção para; não abre buraco.
- `scripts/promover-homolog.py:65-80,151`: a leitura crua (`text` desligado e decodificação UTF-8) só no `git show` dos pareceres, para o CR solto não virar LF no modo texto antes do `frontmatter_limpo`. O caso de CRLF em toda linha segue fora da conta, com teste próprio.
- `bin/forge-testes:171`: o `test_promover_homolog` entra em `FORGE_CHECK`, certo, porque o `LeitoresConcordam` carrega o `bin/forge-check` e precisa rodar quando ele muda.
- Guardas: cada linha de guarda nova ou mudada (corte no LF, separador estranho, lista malformada, leitura crua no chamador, decodificação e modo texto no `git`) tem mutante declarado em `tests/mutantes/v049-promover-frontmatter-leitor-2.json` ou em `tests/mutantes/v049-promover-frontmatter-leitor.json` (as duas trocas antigas realinhadas ao `if` novo), com teste de comportamento do ramo de falha (rc 1 e `parecer '` na saída, ou veredito igual ao do forge-check), não por texto da fonte. O campo `pedido` com sufixo `-2` segue a convenção de outras specs da pasta.
- Escopo: cerca de 10 linhas de código no script, um comportamento (teto H1 respeitado); dois commits em Conventional Commits; fragmento de changelog atualizado.

Rodado à mão: `python3 -m unittest tests.test_promover_homolog`, 77 testes, OK. Mutação: os jobs `mutação (specs do diff)` das três specs do diff estão verdes no CI (run 49710389127, no descendente 0405c0f0, com o mesmo código).

Segurança e QA: pareceres próprios, fora deste review.

- ci: ea9e892edbececf3315fb1107ab85fa5320ba4be verde
Run CI 49688985626 do head, todos os jobs concluídos e verdes; a catraca tem run verde (49689069311) depois da primeira, que espera o rótulo.
