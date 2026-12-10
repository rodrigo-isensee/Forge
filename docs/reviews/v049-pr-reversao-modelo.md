---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pr-reversao-modelo
commit: 4a131cb841532bb49ed307461413db167be8be91
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049, modelo do PR com Critério de reversão e O que não foi verificado (E1.1020)

Escopo: `545340c1..4a131cb8` (base `545340c10540eef73f4bcf95b4ee4bdcb9ebbb77`), 1 commit, 4 arquivos, 74 linhas a mais, nenhuma removida. A etapa revisada é a E1.1016 (cartão PR-REVERSAO-E-CANO, metade do modelo). Não sou o autor.

Veredito sobre `4a131cb8`: **APROVADO**, com 1 recomendado.

## Ferramentas (saída citada, não refeita)
- ci: 4a131cb841532bb49ed307461413db167be8be91 verde
- `gh pr checks 1331`: run 48119310188 (`headSha` 4a131cb8, `conclusion: success`). As suítes 1 a 10 de 10, a instalação, a bateria (passos, python 3.14, verificações longas, pareceres), a catraca e a catraca (conferência) estão em `pass`. Só falta `bateria (espera parecer)`, que depende deste parecer.
- Testes afetados, rodados um por vez com `FORGE_SUITE_PROCS=1`: `python3 -m unittest tests.test_pull_request_modelo` dá `Ran 3 tests` / `OK`, e `python3 -m unittest tests.test_forge_abrir_pr` dá `Ran 46 tests` / `OK`.
- Mutante: o diff não tem guarda nova nem mudada (é markdown e testes), então não há mutante declarado. Isso confere com o PR (`--cobertura` rc 0).

## O que está conforme
- Entregar × commit: o único commit cobre o que a E1.1016 pede. São as duas seções opcionais com comentário de uma linha (`.github/pull_request_template.md:13-17`), o teste novo, o teste em `test_forge_abrir_pr.py` e o fragmento `changelog.d/`. Nenhum item fica pendente.
- Sem trava nova: `tests/catraca.py`, `templates/projeto/` e `tests/config.json` não mudam, e `git diff --stat` da base confirma. `test_catraca_nao_exige_as_secoes_novas` prova o ramo que importa: o modelo sem as seções novas, já preenchido, segue aceito, e a sonda confere que as removeu antes de afirmar. `test_catraca_segue_exigindo_as_obrigatorias` prende as 2 violações do modelo cru.
- O teste do `forge-abrir-pr` usa o modelo real do Forge, sem cópia à mão, e confere rc 0 e as seções vazias no corpo.
- O comentário de cada seção tem uma linha, e o teste prende isso com a regex `^<!-- \S.*\S -->$`. Os nomes estão claros e não há duplicação. `R-NEUTRO`: nada de projeto, e `config.json` está intacto.
- O PR traz `## Critério de reversão` com o sinal medido e o commit a reverter (`R-DECISAO`), além de `## Como medir`.
- O commit segue Conventional Commits em português, com uma mudança coerente. O tamanho fica bem abaixo do teto H1: 6 linhas fora de testes e docs.
- Classe C pelo gatilho `.github/`: os pareceres de devops e segurança são de outros papéis, e eu não os refaço.

## Achados
- A1 (recomendado) .github/pull_request_template.md:14 · Só `O que não foi verificado` diz "sem nada a dizer, apague a seção"; `Critério de reversão` não diz, e o forge-abrir-pr deixa as duas vazias no corpo (o teste novo afirma isso). Alinhar o texto das duas ou fazer o forge-abrir-pr tirar a seção opcional vazia.

## Parecer
Aprovado no head `4a131cb841532bb49ed307461413db167be8be91`. O diff faz o que o cartão pede na metade do modelo, sem trava nova, com testes que provam tanto a ausência de exigência quanto a manutenção das obrigatórias, e com o CI do head verde. A1 é uma inconsistência de texto entre as duas seções opcionais (arquivo:linha `.github/pull_request_template.md:14`; sugestão: alinhar o texto ou limpar a seção vazia no `forge-abrir-pr`; severidade: recomendado). Ela vira cartão depois do merge.
