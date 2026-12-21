---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-check-pr-parecer-defeitos
commit: bed734e710650a09cb5798e2f7106db1872838e3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049, PR 1635 (lote L1 da 0.50.5, defeitos do forge-check pr e parecer; E1.3156)

Etapa E1.3191. Base `1d6dff5bb51535b5c3d8b6b6072256ca4ebbad35`, head `bed734e710650a09cb5798e2f7106db1872838e3`, 12 commits, 17 arquivos (+603 -37). Rótulo `afrouxa-regra` do dono (15:16 UTC) no PR.

## Achados
- A1 (recomendado) tests/mutantes/v049-check-pr-parecer-defeitos-3.json:80 · o motivo da isenta cita os mutantes da condição do `pedido:` (bin/forge-check:510); a guarda isenta (`estrito and ... in VALORES_DO_PARECER`, bin/forge-check:509) é mutada na spec v049-check-pr-parecer-defeitos.json e na v0480-g1-2-delta-2.json. Cite esses.

## Parecer
Aprovado.

O que o cartão pede, nem mais nem menos (checklist 1): os três defeitos do lote L1 estão cobertos.
- CI-ITEM-ACEITA-NENHUM-NO-PARECER: a `conferir_documento` é a fonte única do `docs` e do `pr`; o `cmd_docs` passa a chamá-la sem mudar o comportamento (os mutantes antigos de z075-docs-estrito-delta.json, v047-docs-pareceres-2.json e v0480-g1-2-delta-2.json foram realinhados ao trecho novo e seguem mortos no CI). A `documentos_do_diff_no_estrito` lê só as pastas do contrato que o diff toca, exclui o parecer já escolhido pelo laço (a linha sai uma vez só) e falha fechada com o diff ilegível, como o `docs --base`. O `com_pedido=False` no `pr` é coerente: lá o `pedido:` é o argumento que escolhe os pareceres, e o registro de pedidos não existe no CI.
- PREVIO-FALHA-POR-PARECER-OU-SUITE-FORA: o parecer conferido ilegível vira aviso só no `--previo`; sem ele segue reprovando (bin/forge-check:2411, mutante com os dois ramos). O aviso da suíte do módulo some quando a linha `- ci:` é cobrada e falta (bin/forge-check:2701), coerente com a decisão do dono (suíte inteira só no CI).
- FORGE-CHECK-PR-SLUG-SEM-PARECER: `pedido_do_slug` só troca o slug quando ele é o da branch da ref, nenhum parecer leva `pedido: <slug>` e os pareceres da branch apontam um pedido só; ambíguo mantém o argumento (guardas de bin/forge-check:2164 a 2186, spec v049-check-pr-parecer-defeitos-2.json). A ajuda do `pr` foi atualizada.

Arquitetura e regras (checklist 2): `fora_do_hook` mantém o hook `parecer` (hooks/parecer.py:937 chama `cmd_pr` sem branch nem `pelo_status`) fora da leitura do diff, que fica na catraca e no `pr_da_cli` (guardas de bin/forge-check:2400 e 2475, spec v049-check-pr-parecer-defeitos-3.json); o caminho da promoção (`cmd_pr` sem `pelo_status` na leva) também fica fora, porque `de_trabalho` é falso nela. Sem `--force`, sem custo novo (R-CUSTO), sem termo de projeto (R-NEUTRO).

Legibilidade e tamanho (checklist 3, H1): umas 60 linhas de código no `bin/forge-check` e 1 no `bin/forge-testes`, um comportamento por defeito, dentro do teto de 150. Funções curtas, docstring com o ID da regra.

Testes (checklist 7, 11, 12): `tests/test_forge_check_pr_parecer.py` (21 testes) cobre cada ramo de falha por comportamento, sem ler o texto da fonte; os subprocessos chamam Python com `-I` e ambiente limpo (`ambiente_limpo`, `self.env`). O fixture de dois pedidos ganhou `revisor` e `data` porque o `pr` agora confere o diff no estrito, ajuste correto. Guardas do diff: 23 mutantes em três specs (8, 8, 7), um por linha de guarda.

Isenta (`-3.json`): as duas linhas removidas do `cmd_docs` não perderam a guarda, que existe uma vez só na `conferir_documento` e é mutada na spec v049-check-pr-parecer-defeitos.json e pelos mutantes antigos realinhados. A isenta é legítima; só o motivo cita os mutantes errados (A1, recomendado).

Medida de custo dos hooks: `tests/apoio_volta_unica.py` sobe `interpretador` de 7182872 para 7183160 (+288), com subprocessos iguais (6816) e 557 execuções. Conferi a conta: 7183160 - 7150166 = 32994, 32994 / 7150166 = 0,4614%, dentro da alçada de +0,5% do dono. A medida foi tomada no 3.14 local (delta base/head do mesmo corpus); o CI confere o teto no 3.12, e a suíte do head está verde, então o head cabe no teto declarado. Prova registrada em `tests/provas/v0479-corpus-custo.md`, seção "CI-ITEM-ACEITA-NENHUM-NO-PARECER". Folga restante até +0,5%: 2756 passos (umas 0,039%); o próximo item que suba o teto fica perto da alçada.

Commits (checklist 9): Conventional Commits em português, um por mudança, todos com o ID do cartão; fragmento `changelog.d/v049-check-pr-parecer-defeitos.md` presente.

Conferido por mim, sem rerrodar a suíte:
- `bin/forge-testes tests/test_forge_check_pr_parecer.py`: 21 testes OK (1 processo, afetados).
- `bin/forge-testes tests/test_forge_check_pr.py -k PrevioAceitaOCiDoRevisado`: 4 testes OK.
- `bin/forge-mutante --processos 1 tests/mutantes/v049-check-pr-parecer-defeitos-3.json` no rev bed734e71065: os 7 mutantes morreram (o da base ausente, bin/forge-check:2475, por erro do teste declarado sob o mutante).
- As outras specs do diff (8 arquivos) estão verdes no CI, nos jobs `mutação (specs do diff)`.

- ci: bed734e710650a09cb5798e2f7106db1872838e3 verde
  (gh pr checks 1635, run 50839255546: suíte 3.12 10/10, instalação, mutação das 9 specs do diff, teto de pulados e catraca (conferência) verdes; `bateria (espera parecer)` aguarda os pareceres)
