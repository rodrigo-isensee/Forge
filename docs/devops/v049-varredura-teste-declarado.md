---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-varredura-teste-declarado
commit: b2ac381d9b120904cc6aa685a3bdc9122ff6a521
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-16
---
# Parecer de devops: v049, E1.2480 (PR 1542: varredura de dívida, teste declarado)

Gatilho: classe C pede devops pelos gatilhos (`R-REVIEW`). Escopo: `b6ae261d..b2ac381d`, 4 arquivos: `scripts/varredura-divida.py`, `tests/test_varredura_divida.py`, `tests/mutantes/v049-varredura-teste-declarado.json`, `changelog.d/v049-varredura-teste-declarado.md`.

- ci: b2ac381d9b120904cc6aa685a3bdc9122ff6a521 verde via 00b39918f3c64cb0a26bc518b4063f84a4e5eb7d

## Achados

## Detalhes
**Aprovado.** A mudança não toca `.github/`, `Dockerfile*`, `compose*` nem IaC: nenhum workflow, permissão, ação de terceiros, segredo, cache ou artefato muda. O script só ganha uma constante e um ramo que escolhe o texto do cartão (`corrigir o teste declarado` ou `atualizar o trecho`) conforme a medida que o `forge-mutante --conferir --todas` devolve. Continua só leitura e sem rede.

**Mecânica de entrega.** O fragmento `changelog.d/v049-varredura-teste-declarado.md` segue o padrão (um fragmento por PR, sem editar o `CHANGELOG.md`); nenhum arquivo de versão muda, então não há conferência versão x `CHANGELOG` a fazer neste PR. Sem workflow novo, sem mudança de checks exigidos (`R-CONFORMIDADE`) e sem escrita na `main` (`R-MAIN`).

**Prova local.** `python3 -m unittest tests.test_varredura_divida` na cópia: 13 testes, OK. O teste novo (M5, teste declarado ausente) e as contagens 10 e 9 achados cobrem os dois ramos do cartão.

**Ferramentas.** `shellcheck` presente; `actionlint` e `zizmor` ausentes nesta estação (`which` sem resposta). Não se aplicam: nenhum workflow mudou. Quem instala é `scripts/preparar-estacao.sh`.

## Provas
- `gh pr checks 1542` no head `00b39918`: tudo verde (suíte 10/10 no Python 3.12, instalação 3.14, verificações longas, mutação das specs do diff, mutação da lista, teto de pulados, árvore já provada, catraca e catraca da conferência); os `skipping` são só os jobs de push na `develop`.
- `00b39918` difere do `b2ac381d` só por `docs/qa/v049-varredura-teste-declarado.md`, `docs/reviews/v049.md` e `docs/security/v049.md` (pareceres).

## Custo e rollback
Zero minuto novo de CI e nenhum recurso novo (`R-CUSTO`). Volta: reverter o commit; o único efeito é o texto do cartão sugerido pela varredura.
