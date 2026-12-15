---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-promover-frontmatter-leitor
commit: c11f6ed64a5bee8d11b0af017f87673618835a27
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2427, PR 1540, PROMOVER-FRONTMATTER-LEITOR)

## Achados
- A1 (recomendado) scripts/promover-homolog.py:49 · a regex de chave é cópia da de ler_frontmatter (bin/forge-check:276) sem teste que prenda as duas; se uma mudar, os leitores divergem de novo. Sugestão: teste que compare o padrão das duas fontes, ou leitor único.
- A2 (recomendado) scripts/promover-homolog.py:95 · frontmatter_limpo não confere a lista malformada (valor com `[` sem `]`), que o forge-check dá como erro; fora do critério de chave pedido, mas é a mesma classe de divergência entre os leitores.

## Parecer
Aprovado. O diff faz o que a etapa pede: `frontmatter_limpo` aplica o critério de chave do forge-check (coluna 0, minúscula, sem repetição, linha em branco aceita, fechamento `---`) e o `contrato: 0` sem `parecer` só sai da conta com ele; o resto cai no ramo de hoje e para com `parecer ''`. O leitor `frontmatter` e o caso comum não mudam.

Leitura (regras "leitura" do praticas.md que alcançam o diff):
- Escopo: um comportamento, 17 linhas incluídas e 1 removida no script (teto H1 respeitado).
- Direção da divergência que sobra (`splitlines` no script, `split("\n")` no forge-check): o script fica mais estrito, nunca mais frouxo; não abre buraco.
- Guardas: cada linha de guarda nova (regex de chave, fechamento, linha em branco, os dois operandos do `if not m or ...`, o operando novo do `elif`) tem mutante declarado em `tests/mutantes/v049-promover-frontmatter-leitor.json` e teste do ramo de falha por comportamento (rc 1 e `parecer ''`), não por texto da fonte. O `return False` final é inalcançável pelo `elif` (frontmatter sem fechamento já dá `campos is None`): mutante equivalente, sem achado. A guarda do `contrato: 0` com `parecer` foi realinhada em `tests/mutantes/v049-promover-contrato-zero.json` (AR-12).
- Testes: as três formas (indentada, maiúscula, repetida) em subTest com rc 1; a linha em branco segue fora da conta. Rodei `python3 -m unittest tests.test_promover_homolog.Pareceres`: 12 testes, OK.
- Commit único, Conventional Commits em português, fragmento em `changelog.d/`.

Mutação: carga alta na máquina; vale o job do CI no head, verde para as duas specs do diff (`mutação (specs do diff)` de `v049-promover-frontmatter-leitor.json` e de `v049-promover-contrato-zero.json`).

Segurança e QA: pareceres próprios, fora deste review.

- ci: c11f6ed64a5bee8d11b0af017f87673618835a27 verde
Run 49663447221 do head; todos os checks concluídos e verdes, fora `bateria (espera parecer)`, que espera este parecer.
