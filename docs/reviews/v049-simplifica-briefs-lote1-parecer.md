---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-simplifica-briefs-lote1-parecer
commit: d8258f80fe2dcb13f2b08e5fac22c15e727288eb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049 (E1.2540, revalidação do E1.2505, SIMPLIFICA-BRIEFS lote 1, PR 1559)

Revalidação (H3, R-REVIEW): li só a saída de `forge-check parecer delta docs/reviews/v049-simplifica-briefs-lote1-parecer.md`, intervalo `1f6fae54..d8258f80`, 4 arquivos no domínio: `changelog.d/v049-simplifica-briefs-lote1-parecer.md`, `skills/briefs-e-conferencia/envio-de-parecer.md`, `skills/checagem-do-brief/por-tema.md`, `tests/test_forge_check_pr.py`. Fora dele, nada relido.

## Os achados da 1.ª rodada (parecer em 1f6fae54)
- A1 resolvido: `skills/checagem-do-brief/por-tema.md:9` mantém o `forge-check pr <pedido> --previo` em todo caso e devolve o trecho "a autoria e a validade do parecer são cobradas antes do QA, não só no merge"; o `forge-check docs` fica dito como não sendo a prova. Não afrouxa: nada a levar ao dono.
- A2 resolvido: "Aprovado com o CI do `commit:` pendente não se emite" (`por-tema.md:9` e `envio-de-parecer.md:17`), com remissão ao PARECER-LE-O-CI.
- A3 resolvido: a proposta em patch sem PR espera `rc!=0` com a linha `ci:` como única violação, e o parecer cita a prova do autor no lugar do CI (`envio-de-parecer.md:17`).
- A4 adotado: o mesmo comando, com o esperado escrito por caso (aprovado `rc=0`; reprovado, a linha do veredito como única violação; sem PR, a linha `ci:`).

## Teste novo
`tests/test_forge_check_pr.py:731` (`ProvaDoParecerPorCaso`): os 4 casos chamam `pr_da_cli(..., previo=True)` e `cmd_docs` no mesmo parecer e afirmam a lista exata de violações (igualdade, não substring) para o aprovado, o reprovado, o aprovado sem `- ci:` e o parecer fora do commit; os dois últimos provam que o `docs` sai vazio onde o `--previo` recusa, que é o argumento do A1. Rodei a classe na cópia: 4 testes, OK. O diff não muda guarda de código (`bin/` intocado), então não há mutante a declarar.

O fragmento do changelog acompanha o texto novo. Regras de leitura alcançadas: R-REVIEW (PARECER-LE-O-CI), R-PROVA, R-DECISAO (não há afrouxamento). Ferramentas: o CI do head (run 49775236592, `headSha` d8258f80) está verde, mutação das specs do diff incluída; `bateria (espera parecer)` aguarda este parecer.

## Parecer
Aprovado.

- ci: d8258f80fe2dcb13f2b08e5fac22c15e727288eb verde
