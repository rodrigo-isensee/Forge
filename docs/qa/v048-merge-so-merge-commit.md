---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-merge-so-merge-commit
commit: fded344391e998cc7fb2ada1874d863cae03f2fe
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 MERGE-SO-MERGE-COMMIT-NA-DEVELOP (E14.383, PR 1009, delta das voltas 1 e 2)

- ci: fded344391e998cc7fb2ada1874d863cae03f2fe verde

## Delta conferido
`forge-check parecer delta` (d08bfc54..fded3443, sem o que veio da base): tests/test_hook_parecer.py, tests/apoio_volta_unica.py, tests/provas/v0479-corpus-custo.md, docs/regras/R-FLUXO.md, docs/adr/0012-main-por-merge-commit.md. O código do hook (`hooks/parecer.py`) não mudou no delta.

## Achados da 1ª rodada
| Achado | Resultado |
|---|---|
| A1 ambiente do git no test_hook_parecer | resolvido: o módulo monta `AMBIENTE` com `ambiente_git.sem_manutencao`; `test_ambiente_git` 20 testes OK (local) |
| A2 medida do corpus | resolvido: `MEDIDA_DO_CORPUS` 6092831 (6090571 da develop + 2260), total +22352 sobre 5897219 = 0,379% (< 0,5%), prova em tests/provas/v0479-corpus-custo.md; `test_hooks_volta_corpus` 34 testes OK (local) |
| A3 (do review) R-FLUXO e ADR 0012 | resolvido: R-FLUXO diz develop e homolog por merge commit (dono, 29/11); a ADR 0012 ganha nota datada citando a DECISÃO DO DONO de 29/11 09:05 e o critério de reversão; sem "squash" restante em R-FLUXO |

## Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| ambiente do git só pelo ponto único | test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico | ponto único de git | passou |
| hook recusa squash/rebase e avisa sem método (6 testes da 1ª rodada) | test_hook_parecer.SoMergeCommit | `--squash`, `--rebase`, sem método, base release | 6 OK com o ambiente novo |
| corpus dentro do teto | test_hooks_volta_corpus.test_corpus_nos_dois_hooks | teto do interpretador | passou |
| regra e ADR para merge commit | leitura do diff (docs) | n/a | conforme |

## Cenários e resultado real
- CI do head fded3443 (gh pr checks): suíte partes 1 a 5 pass, bateria (python 3.14, pareceres, passos, verificações longas), teto de pulados, instalação, árvore já provada pass; bateria (espera parecer) e catraca (espera rótulo) pass; nenhum falho.
- vermelho: sem teste novo no delta (a 1ª rodada já provou os 4 vermelhos contra a base); o delta só conserta ambiente e medida.
- mutantes: `bin/forge-mutante tests/mutantes/v048-merge-so-merge-commit.json tests/mutantes/v048-merge-so-merge-commit-2.json --processos 4`, rev=fded344391e9: E14306-M1 a M14 morreram, rc 0. O hook não mudou no delta; rodei todos como controle.
