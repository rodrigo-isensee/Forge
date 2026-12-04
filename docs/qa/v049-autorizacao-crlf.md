---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-autorizacao-crlf
commit: 72fa3db8f264085fbb26d8a3b3930657c63d153f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (E1.104, PR 1167, AUTORIZACAO-FRENTE-CRLF)

Diff `629e298e..72fa3db8` lido: `bin/forge_autorizacao.py:256` (uma linha de código), `tests/test_autorizacao.py`, spec de mutantes e fragmento. O único commit depois dele (`36930e6f`) é o parecer do review, só em `docs/reviews/`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CRLF e mistura CRLF/LF leem como LF (a frente deixa de ler vazia) | `Frente.test_crlf_ou_mistura_de_fins_de_linha_le_como_lf` | fim de linha; corpo depois do fecho não vale | passou |
| `\r` solto, `\r\r\n`, `\v` e U+2028 não quebram linha; frente sem fecho segue vazia | `Frente.test_crlf_malformado_segue_recusado_e_cr_solto_nao_quebra_linha` | separador de linha; sem fecho | passou |
| Frente forjada `reprovado\rparecer: aprovado` fica num valor só | mesmo teste (valor com `\r` dentro) | forja por `\r` | passou |

## Verificação
- ci: 72fa3db8f264085fbb26d8a3b3930657c63d153f verde
- `gh pr checks 1167`: run 47259440955 no head `72fa3db8` concluído com sucesso; o run do descendente `36930e6f` (47261565883), só com o parecer do review, também verde. Pendente só `catraca (espera rótulo)`, por desenho (arquivo protegido).
- Vermelho (`bin/forge-testes --vermelho 629e298e --modulos test_autorizacao`, `base=629e298e1d62 head=36930e6fbe2e`): `test_crlf_ou_mistura_de_fins_de_linha_le_como_lf · H=ok · B=falha · prova (asserção)`. O teste de malformados passa na base (guarda de regressão contra a troca perigosa; quem o prova são M2 e M3).
- Mutantes (`bin/forge-mutante tests/mutantes/v049-autorizacao-crlf.json`, carga 5,9): M1 morreu, M2 morreu, M3 morreu (`bin/forge_autorizacao.py:256`). Uma linha de guarda mudada, três mutantes (sem a troca, todo `\r` por `\n`, `splitlines`): sem sobrevivente.
- Suíte inteira não rodada aqui (ordem do dono); vale o CI do head.
