---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-classe-t-contra-ci
commit: 3425d65e5362c5cd182c13f43c3897c9cb75ff09
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1209, E1.494)

- ci: 3425d65e5362c5cd182c13f43c3897c9cb75ff09 verde
- detalhe do CI: `gh pr checks 1209` no head 3425d65e, todos `pass` (suíte 1/10 a 10/10, instalação, passos, verificações longas, python 3.14, teto de pulados, `bateria (pareceres)`); a catraca vale pelo run 47527529100 (`catraca` e `catraca (conferência)` verdes). O run 47527444861 da catraca, no mesmo head, ficou vermelho só no passo "Rodada mais nova no mesmo head decide", por desenho (há rodada mais nova; esta não decide): não é defeito do diff e não segura o merge. O `mergeStateStatus` BLOCKED de agora vem do `bateria (espera parecer)` pendente e do rascunho, não desse run.

## Escopo conferido
Diff `2191ba45...3425d65e` (base do brief): `bin/forge-check` (+25 −5), `bin/forge-testes` (+1 −1), `tests/test_classe_tres_pareceres.py` (5 casos), `tests/mutantes/v049-classe-t-contra-ci.json` (M1 a M5), `tests/apoio_volta_unica.py` (teto do corpus), 10 fixtures de `tests/hooks/parecer/`, `tests/test_fechar_forge_check_real.py`, `tests/test_pr_hook_rapido.py` (docstring) e o fragmento `changelog.d/v049-classe-t-contra-ci.md`. Os itens do Entregar do autor (E1.363, E1.480, E1.483) têm commit: 6c3e0a9d, f8bfd2b7, 7be21855 e 3425d65e.

## Checklist
1. Pedido: `tres_da_catraca` soma review, QA e segurança (fonte única `catraca.TRES_PARECERES`, sem lista duplicada à mão) só quando a raiz é o Forge (`e_o_forge`) e a base, sem `origin/`, `refs/remotes/origin/` ou `refs/heads/` (`BASE_SEM_PREFIXO`, ancorada no início), não está em `catraca.BASES_DE_PROMOCAO`. Entra nos dois pontos pedidos (`cmd_classe` e `exigidos_do_pr`); os herdeiros (entrega, parecer agregar, proximo, H8) leem o `exigidos_do_pr`. A classe não muda: `classe_da_entrega` não foi tocada e o teste do caso T confere `("T", TRES)`.
2. Projeto e promoção: fora do Forge devolve `((), [])` (caso `ProjetoSegueAClasse`, só `review`); na base `main` e `origin/main`, só a classe (caso `test_promocao_segue_a_classe`). Na catraca do CI, a promoção aceita sai antes do `cmd_pr` (`promocao_aceita`) e o `exigir_os_tres` dela faz a mesma união, então a soma é idempotente lá. Ver A1 para a base por sha numa base de promoção.
3. Legível e simples: uma função de 7 linhas, docstring com a origem; `pareceres_exigidos` ganha um parâmetro com padrão vazio, compatível com as outras chamadas.
4. Erros: catraca que não carrega devolve `((), [])`, e a classe já vira C com os três (falha fechada, como antes).
7. Testes: 5 casos de comportamento, por subprocesso com ambiente limpo e `python -I` no `classe`, e pela função no `exigidos_do_pr`; um mutante por guarda mudada (M1 a M5: Forge, promoção, os dois `or gatilho_dos_tres` e a união), cada um apontando um teste do ramo. Não rodei mutante (o brief proíbe nesta máquina).
9. Commits: quatro, um por mudança coerente, Conventional Commits em português.
Tamanho (H1): 26 linhas de código (`git diff --numstat`: `bin/forge-check` 25+5, `bin/forge-testes` 1+1), dentro das 150.

## Teto do corpus
`MEDIDA_DO_CORPUS` vai a `subprocessos: 6816` e `interpretador: 7150166`. A DECISÃO DO DONO de 2026-12-05 10:34 (1a) autoriza 6816 subprocessos e até +6,7% de passos: 6725773 × 1,067 = 7176400; o valor gravado é +6,31% (7150166), abaixo do autorizado, e a medida citada (run 47523990015, parte 3/10, 7150626 − 460) bate com o comentário. `RUIDO_DO_CORPUS` segue zero. O comentário cita a decisão e o motivo, como pede `R-DECISAO`.

## Testes afetados
`LC_ALL=C.UTF-8 FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_classe_tres_pareceres tests.test_hooks_volta_corpus tests.test_fechar_forge_check_real`: `Ran 49 tests in 177.763s`, `OK`.

## Achados
- A1 (recomendado) bin/forge-check:1301 · a promoção sai só do nome da base; com base por sha (catraca do CI) ou `None` (`base_do_delta` com o head contido na base), PR para homolog ou main fora da promoção aceita passa a pedir os três. Endurece, não afrouxa; decidir pelo `base_ref` ou dizer no docstring.

## Parecer
Aprovado. Os três pareceres da catraca entram só no Forge e fora da promoção, nas três formas de base pedidas, sem mudar a classe; projeto e promoção por nome seguem como antes; o teto do corpus fica dentro do que o dono autorizou; 26 linhas de código; CI do head verde, com o vermelho antigo da catraca superado por desenho. A1 é recomendado e vira cartão depois do merge.
