---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-testes-remocoes
commit: 73e87adfdc072363e799590f52fe30f6ca4a13c1
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049 (E1.2543, PR 1561, auditoria dos testes: juntar, tirar ou manter, classe T)

Primeira rodada, sobre o diff `32744177..73e87adf` (2 arquivos, 68+): `docs/qa/auditoria-testes-2611-remocoes.md` e o fragmento `changelog.d/v049-auditoria-testes-remocoes.md`.

## Achados
- A1 (bloqueante) docs/qa/auditoria-testes-2611-remocoes.md:1 · `forge-check docs --base develop` falha: "sem frontmatter no topo (ADR-0004)". `docs/qa/` é a pasta dos pareceres de QA, todos com frontmatter. Mover para `docs/avaliacoes/` com o `versao:` da fonte, ou dar o frontmatter que a ferramenta aceitar.

## Parecer
Reprovado só pelo A1; o conteúdo está correto.

- Escopo: nada muda teste, regra, `tests/config.json` nem código; só o documento e o fragmento. O fragmento (`### Alterado`, uma linha, sem editar o `CHANGELOG.md`) descreve o item sem exagero.
- Conferência por amostra na `develop` do Revisar-sha (leitura, sem rodar teste): os nomes de T-1 a T-10 e F-1 existem nas classes e arquivos citados (T-1 em `ParecerCurto`, como o documento corrige); T-2 tem 1 teste; o título de T-5 aparece 1 vez em `tests/config.json`; `bin/forge-testes:82` traz a frase de T-7 e `tests/test_testes_tocados.py:1223` a exige; T-8 tem 12 testes, T-9 14 (5+5+4), T-10 2; `testes_fora_do_ci` é `{}`; `pesos-d4.json` tem 366 entradas, 7.425,3 s, regravado em 30/11, e os pesos citados (26,5, 5,7, 37,0, 5,7, 23,4, 160,2, 163,6, 0,0) batem; 427 arquivos `tests/test_*.py` e 1.857 specs batem. Os dois patches de T-8 existem.
- Marcas medido, estimado e não medido coerentes; as lacunas (CI de 27/11 não refeito, 27 testes de frase não listados) estão declaradas, sem inventar linha. Cada remoção termina em pergunta ao dono, sem decidir (`R-DECISAO`).
- A1: a seção 0 recusa, com razão, uma segunda auditoria no caminho antigo, mas grava esta em `docs/qa/`, onde o `forge-check docs` exige o frontmatter de parecer (ADR 0004). A correção é de lugar ou de cabeçalho, sem mexer no texto.
- Regras "ferramenta": suíte, catraca, mutação e instalação vêm do CI do head, abaixo. Regras "leitura" que alcançam o diff: neutralidade e IDs de regra citados sem copiar, sem desvio.

- ci: 73e87adfdc072363e799590f52fe30f6ca4a13c1 verde
Run 49770872301: suíte 10/10, catraca (conferência), mutação, instalação e bateria (passos, pareceres, verificações longas) verdes; só "bateria (espera parecer)" pendente, que espera os pareceres.
