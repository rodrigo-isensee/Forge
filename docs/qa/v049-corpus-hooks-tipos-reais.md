---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-corpus-hooks-tipos-reais
commit: f993567e59bd639b39a57ec7cbcc3db366a800b5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 (E1.1117, PR 1352, cartão CORPUS-HOOKS-COM-TIPOS-REAIS)

- ci: f993567e59bd639b39a57ec7cbcc3db366a800b5 verde

Diff lido: `684ba709..f993567e`, só `tests/test_corpus_tipos_reais.py` (novo) e o fragmento de changelog; nenhum arquivo em `hooks/` muda.

## Achados
- A1 (recomendado) tests/test_corpus_tipos_reais.py:54 · Espaço no fim de linha em 54, 56, 79, 83, 86 e 88 (já visto no review); tirar na próxima mexida no módulo. Vira cartão depois do merge.

## Critério → teste → resultado
Obrigação: a medida de pronto do E1.1115 (corpus com todos os tipos do transcrito real, um caso por tipo no hook `recibo`, sem mudar a volta).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Corpus com um registro por tipo (26 soltos, 30 subtipos de attachment, 9 de system) | `test_corpus_tem_um_registro_por_tipo_do_transcrito_real` | mínimo de 60 afirmado (guarda de suíte vazia); `queued_command` fora | passou |
| Um caso por tipo em toda fresta da rodada, volta igual à de sem ele | `test_cada_tipo_em_toda_fresta_da_rodada_nao_muda_a_volta` (65 subcasos, cala e volta) | registro antes de cada registro, no começo e no fim | passou |
| Todos juntos pelo hook real, em subprocesso | `test_todos_os_tipos_juntos_no_hook_real` (cala rc=0, volta rc=2) | ambiente limpo, `-I`, sem `erros.log` | passou |

## Cenários e resultado real
- Cópia própria (`forge-copia clone ... --revisao`), head da branch `bc615f6f` (descendente só de docs/reviews/ e docs/security/ do `f993567e`). `FORGE_SUITE_PROCS=1`, um módulo por vez: `tests.test_corpus_tipos_reais` 3 OK; `tests.test_hook_recibo` 58 OK.
- Vermelho com mudança proposital em `hooks/recibo.py`, revertida por `git checkout` (`git status --short` vazio depois):
  - `de_conversa` conta todo `attachment` como conversa: `tests.test_corpus_tipos_reais` FAILED (failures=31: 30 subtipos de anexo e o hook real, caso `volta`); `tests.test_hook_recibo` segue OK (58). O corpus pega o que a suíte antiga deixava passar.
  - `de_conversa` sempre verdadeiro: FAILED (failures=67: 65 subcasos e os 2 do hook real).
  - Hook restaurado: 3 OK de novo.
- Dados: valores neutros (UUIDs zerados, `example.invalid`, `/projeto`, `dono/repo`, `conta`, `org`); sem e-mail, segredo, caminho de máquina nem termo de projeto. Não afrouxa regra: nenhum hook, invariante ou regra mudou.
- Mutante declarado: não se aplica. O pedido não muda linha de guarda (0 linhas de código); as duas mudanças propositais acima fazem o papel de sonda sobre a guarda existente.
- CI: check-runs do `f993567e` todos `success` ou `skipped` (suíte 10 partes, `bateria (pareceres)`, `bateria (suíte verde, falta parecer)`, `catraca`, instalação, teto de pulados). A suíte inteira não foi rodada à mão.

## Parecer
Aprovado no head `f993567e`. O corpus prova o filtro `de_conversa` do `recibo` tipo a tipo, é neutro e não afrouxa nada; A1 é recomendado.
