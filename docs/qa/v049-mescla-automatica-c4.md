---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c4
commit: c0e9406db556f1a5170e4775be790397a81102eb
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049-mescla-automatica-c4 (E1.2946, PR 1599, revalidação da volta E1.2944)

afrouxamento real: não. O delta desde o 4d45642f só toca specs de mutantes e um subTest de teste: nenhum arquivo de portão muda, nenhuma regra com ID é afrouxada; o teste e o mutante que mudam ficam iguais ou mais estritos.

## O que mudou (`forge-check parecer delta`, 4d45642f..c0e9406d, domínio código e testes)
`tests/mutantes/v049-merge-esperar-pareceres.json`, `tests/mutantes/v049-mescla-automatica-c3-2.json`, `tests/mutantes/v049-mescla-automatica-c4.json`, `tests/test_fechar_automatico.py`. Nenhum código de produção.

## Reteste dos achados da rodada anterior
| Achado | Reteste | Resultado |
|---|---|---|
| A1 (bloqueante): `de` sem âncora única | `python3 -m unittest tests.test_forge_mutante.ConferirTodas tests.test_reval_delta` no c0e9406d: `Ran 22 tests in 17.532s`, `OK`, rc=0. E2 de v049-merge-esperar-pareceres passa a `...não descende do $nome_de`; M15-M17 de c3-2 passam a `for pasta in reviews qa security; do parecer_aprovado_puro` (o laço da linha 2749 de `bin/forge-fechar`, único com essa cauda; o do herda, linha 2750, usa `parecer_herda_so_parecer`) | corrigido |
| A2 (bloqueante): `README.md` fora da lista | o subTest cita `docs/x.md`; `tests.test_reval_delta` passa (no comando acima); o caso continua parando (arquivo fora da lista exata do parecer) | corrigido |
| A3 (recomendado): die de `parecer_herda_so_parecer` sem mutante | M17 declarado `equivalente` em c4. Julgado e aceito: `parecer_aprovado_puro` roda para as 3 pastas (linha 2749) e cada uma ou grava o `commit:` de 40 hex em `commits_pareceres` (linha 2710) ou dá `die` antes; só depois o laço do herda (linha 2750) corre, nas mesmas 3 pastas. O `die` da linha 2716 não é alcançável pelo CLI; é defesa em profundidade | corrigido (equivalente aceito) |

## Prova de que o CI do head fecha
`gh run view 50500680876 --json headSha` = c0e9406db556f1a5170e4775be790397a81102eb. `gh pr checks 1599`: suíte partes 1 a 10 pass (inclusive 7/10 e 9/10, que falhavam), mutação das 3 specs do diff pass (merge-esperar-pareceres 3m33s, c3-2 1m5s, c4 1m34s), mutação (lista das specs) pass, catraca e catraca (conferência) pass, parecer-seguranca pass. Pendentes só bateria (espera parecer) e pareceres, que esperam este parecer e o de review.
Vermelho antes do verde e a tabela critério → teste → resultado da 1ª rodada seguem valendo: o delta não muda nenhum teste de regra além do subTest trocado.
Janela de carga: não aplicável (não é velocidade nem E2E).

- ci: c0e9406db556f1a5170e4775be790397a81102eb verde
- suíte: python3 -m unittest tests.test_forge_mutante.ConferirTodas tests.test_reval_delta rc=0 módulos=test_forge_mutante,test_reval_delta
