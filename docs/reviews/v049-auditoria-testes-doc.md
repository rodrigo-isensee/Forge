---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-testes-doc
commit: a5e46a5cdf7ab4070fcb556e7622253474c6db49
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1618, PR 1415, entregas E1.1606, E1.1617 e E1.1631)

Instância diferente do autor. Diff lido: `711643cd..a5e46a5c` (3 commits: d1eba2b7, 765dbf38, a5e46a5c). Primeira rodada: não havia parecer de review do pedido nesta branch (`forge-check parecer delta` sem arquivo).

- ci: a5e46a5cdf7ab4070fcb556e7622253474c6db49 verde

Linha acima lida em `gh pr checks 1415` com o head em a5e46a5c: as 10 partes da suíte, a instalação, os passos, as verificações longas, o teto de pulados e a catraca (conferência) verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

## O que foi conferido
- **Escopo:** `gh pr diff 1415 --name-only` dá só `changelog.d/v049-auditoria-testes-doc.md` e `docs/qa/auditoria-testes-2611.md` (125 linhas, só documento; fora do teto H1). Nenhum teste, hook, script ou regra mudou: nada que recusa passa a passar (`R-DECISAO`).
- **Seção 4 só recomenda:** T-1 a T-10 e F-1, F-2 são propostas ao dono, uma por uma; a página diz "Nenhuma foi aplicada" e o diff confirma.
- **E1.1631:** a5e46a5c troca, em T-2, a cópia da frase de `R-DECISAO` pela citação do ID; o documento cita `R-DECISAO` pelo ID nas linhas 4 e 76. AntiDuplicacao e Neutralidade verdes no CI do head.
- **Fragmento:** tipo `Adicionado`, um dos três de `bin/forge-changelog` (`TIPOS`), texto diz o que entra e que nada foi tirado.
- **Números contra o comando citado** (recalculados, sem rodar teste):
  - CI (seção 9, `gh api .../workflows/ci.yml/runs?created=<dia>..<dia>`): run verde com mediana 10,2 min (relatório 10,2), p90 19,4 a 19,6 conforme o corte de 27/11 (relatório 19,5), máximo 42,8 (relatório 42,8).
  - `tests/pesos-d4.json` em 0ee707eee, só os módulos com arquivo: 261 módulos, 4.021,5 s, os 25 maiores 52,2% (relatório 261, 4.022 s, 52%); T-9 soma 61,7 s e T-10 27,2 s, iguais.
  - `tests/mutantes/*.json` em 0ee707eee: 1.164 specs e 8.269 mutantes, iguais.
- Regras "decidida por: leitura" do `praticas.md`: nenhuma alcança `docs/qa/` nem `changelog.d/`.

## Achados
- A1 (bloqueante) docs/qa/auditoria-testes-2611.md:1 · sem frontmatter (ADR 0004): `forge-check docs --base develop` dá rc=1 "frontmatter: sem frontmatter no topo"; os outros docs/qa/ trazem `tipo: qa`. Pôr o frontmatter do tipo certo ou mover a uma pasta sem contrato, com forge-check docs rc=0.
- A2 (recomendado) docs/qa/auditoria-testes-2611.md:22 · "261 módulos" do pesos-d4.json: o arquivo em 0ee707eee tem 309 entradas; 4.022 s e 52% só batem filtrando as 48 de módulo sem arquivo, e o texto não diz o filtro. Escrever o filtro junto do número.
- A3 (recomendado) docs/qa/auditoria-testes-2611.md:18 · 2.770 runs depende da hora da leitura em 27/11: o comando da seção 9 dá 2.715 até 26/11 e 2.960 com o dia 27 inteiro. Anotar a hora do corte da janela.

## Parecer
Reprovado por A1. O conteúdo está certo: o PR entrega o relatório e o fragmento pedidos, sem tocar teste nem regra; a seção 4 só recomenda; `R-DECISAO` vai pelo ID; os números conferidos batem com os comandos citados. Mas o documento novo entra em `docs/qa/` sem o frontmatter da ADR 0004, e o `forge-check docs --base develop` (PQ-3 deste portão, e também o `bin/forge-check` da própria branch) sai com rc=1; o CI verde não roda essa checagem. Defeito provado pela ferramenta, corrigível só no documento. A2 e A3 são de reprodutibilidade, não mudam conclusão: viram cartão nas ideias depois do merge.
