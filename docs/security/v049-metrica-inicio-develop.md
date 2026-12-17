---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-metrica-inicio-develop
commit: ad78116cd13ceedf9e5d03f29d9149977e0526ff
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049, E1.2609 (PR 1564, revalidação da volta 2)

## Gatilhos
Gatilhos: ferramenta de `bin/` que lê entrada não confiável (assunto, datas e pais de commit do git, nomes de tag).

## Detalhe dos achados
**Delta lido** (`forge-check parecer delta`, a6527606..ad78116c): no domínio, só `bin/forge-contador:24-25` (`RAMO_FORA` perde o `[\w.]*$` e fica `[/-]release-\d`, e o comentário). O teste novo e a spec de mutação estão fora do domínio; li só o teste, para conferir o caso.

**`RAMO_FORA` (`bin/forge-contador:24`), sem achado:**
- Custo: a expressão segue presa ao início da linha, com um `\S*?` preguiçoso e três alternativas fixas, sem quantificador aninhado, então o custo é linear. Sonda local com assuntos de 180 a 210 mil caracteres (`-release-` repetido, `release-x` repetido, `/homolo` repetido, `a` repetido): até 18 ms.
- Classificação: `release-0.49.4-com-1341`, `release-0.50.0`, `v049-release-0500b` e `homolog` ficam fora; `release-notas`, `release-fix-x` e `main-x` contam como item. Efeito lateral: um ramo como `feat-release-2fa`, ou um dono de fork cujo nome tem `-release-<dígito>`, também fica fora da conta. Isso só afeta a integridade da métrica de ritmo. Quem renomeia a própria branch ganha, no máximo, deixar de ser medido: não há leitura, escrita nem execução nova, e o assunto continua passando pelo filtro de controle (`CONTROLE`) antes da saída. Por proporcionalidade (`R-SEGURANCA`), não é vulnerabilidade.
- O que estava limpo no parecer anterior (git com lista de argumentos, sem escrita, data ilegível tratada como "não medido") não foi tocado pelo delta.

**Achados anteriores:** nenhum aberto (o A1 da volta 1 foi corrigido no parecer de a6527606).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do PR no head 7f376f21 (run 49954995159, concluído com sucesso). De ad78116c a esse head só entraram pareceres de review e QA, sem código. Ficaram verdes a suíte 10/10, a instalação, a bateria (verificações longas e pareceres) e a mutação, com as quatro specs do diff, `-3.json` incluída. Local: `tests.test_forge_contador` (74 testes) e `tests.test_forge.AntiDuplicacao` passaram. Ferramentas: gitleaks, Semgrep e zizmor não estão no PATH (lacuna). O delta não toca workflow nem traz segredo, o que conferi na leitura.
