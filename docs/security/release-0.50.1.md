---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.1
branch: melhoria/release-0501-catraca-so-pareceres
commit: 78bf347d4bd575e67b39749fe7885bee2908fda7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-17
---
# Review de segurança: release-0.50.1, AQ-5 no PR só de pareceres (PR 1570, E3.13)

Escopo: diff `f38d1d3f..78bf347d` (`bin/forge-check`, testes, specs de mutantes, fragmento), opção (b) do desenho da E3.7, escolhida pelo dono em 17/12 08:41. Afrouxamento de controle da fábrica com o rótulo `afrouxa-regra` no PR.

## Gatilhos
Gatilhos: controle da fábrica (portão AQ-5 do `forge-check pr`, lido pela catraca), afrouxamento de regra.

## Resumo
Aprovado. O afrouxamento só se aplica quando o `commit: X` é equivalente a `commit: R`. R é o merge-base, e `R..X` só traz pareceres do próprio PR (A ou M, modo 100644, nome na forma, branch, pedido e tipo da pasta). Depois do afrouxamento, o veredito segue para o `commit_vale(X, head)` de hoje (`bin/forge-check:2536-2540`). Logo, o PR não ganha nada que já não ganharia com `commit: R`. A catraca e o coletor do CI não mudam.

## Ataques da E3.5 que se aplicam à opção (b), conferidos
- A1, A5 (código no PR, código que entra e sai): `pr_so_de_pareceres` exige `merge-base(base, X) == sha_a_revisar(X)` (`bin/forge-check:4136`). Testado por `test_a1_e_a5_commit_de_codigo_no_pr`. Sondei a mais: `hooks/*.py`, `tests/catraca.py`, `bin/forge-check` e o workflow no PR caem na recusa de hoje.
- A2 (arquivo livre que não é parecer): é uma lista positiva, com `fora_de_parecer` (raiz da pasta) e `tipo_da_pasta` (`bin/forge-check:4146`, `:4160-4162`). Testados os 7 nomes da lista.
- A3 (aceite forjado): só vale com `parecer: aprovado` (`:4134`). `docs/security/aceites/` é subpasta e cai no A2. Testado.
- A4 (merge no PR): `fora_de_parecer` recusa quando há mais de um pai. Testado com merge real em `R..X`.
- A6 (nome): `NOME_DE_PARECER_DO_PR` em fullmatch (`:4104`, `:4158`). Testados `_modelo.md`, maiúsculas, `.md.py` e subpasta. Sondei a mais `README.md`, pasta com letra cirílica, nome com quebra de linha, nome com caractere de largura zero e `.md` sem nome: todos recusados.
- A7 (outro pedido, outra branch, tipo de outra pasta): o frontmatter é lido em X (`:4160-4162`). O positivo `-leva.md` vale. Testado.
- A8 (symlink, 100755, gitlink, D, T): recusados por status e modo (`:4158`). Testados os cinco.
- A9, A10 (X fora do head, R antigo): ancestralidade e merge-base (`:4136`). Testados. Sondei a mais: X que já entrou na base não vale, porque o merge-base passa a ser o próprio X.
- A11 (forma do `commit:`): `SHA40.fullmatch` antes de qualquer git (`:4132`). `merge-base` com `--end-of-options`. Testados o abreviado, a tag e a expressão relativa.
- A13 (X igual ao head, acima do teto): testados os dois.
- A14 (recomendado, fechado): mensagem sem a dica de R no PR com `KANBAN.md` (`:4120-4123`). Testado.
- A21 (mutantes e ambiente): as três specs `tests/mutantes/release-0501-catraca-so-pareceres*.json` cobrem uma guarda por condição, mais os ramos de git que falha. O CI do head as mata. Os testes limpam `GITHUB_*` e `GH_*`.
- Não se aplicam à opção (b): A12 (nada se lê do JSON), A15 e A16 (a `conferir_publicacao` não muda) e A17 (sem workflow). A20 é questão de ordem: este PR tem código e passa pela catraca da base como qualquer outro.
- A mais, fora dos ataques: um commit de código depois de X continua desatualizando o parecer pelo `commit_vale` (sondado com o review e com o QA).

## Detalhe dos achados
Sem achado. Observação fora do delta, que não é achado: o `veredito_do_parecer` devolve None para um `commit:` com maiúsculas, porque o `COMMIT` em `bin/forge-check:2533` é anterior a este PR. Quem recusa a forma é o `forge-check docs`, e o comportamento não mudou aqui.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Suíte: CI do head 78bf347d com 28 checks verdes, incluindo a instalação e as quatro specs de mutação do diff. Só `bateria (espera parecer)` fica pendente, à espera dos pareceres. Rodei localmente a classe `AQ5PrSoDePareceres` (16 testes OK) e as sondas acima, num repositório temporário. Ferramentas que faltaram no PATH: gitleaks, semgrep, zizmor e actionlint. É uma lacuna, mas o diff não traz segredo nem workflow (lido à mão).
