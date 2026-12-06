---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teto-motivo-visivel
commit: 80270cb0048bf8b08a41c21a918f7d2ce21d4e09
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049 teto com motivo visível (E1.728, PR 1281)

- ci: 80270cb0048bf8b08a41c21a918f7d2ce21d4e09 verde

## Achados
- A1 (recomendado) bin/forge_tamanho.py:16 · motivo só de entidade ou tag HTML (&nbsp;, <br>) passa em tem_motivo e renderiza em branco; fora da E1.715 (comentário HTML); vira cartão depois do merge (TETO-EXCEDIDO-MOTIVO-VAZIO)

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.715: motivo dentro de comentário HTML não libera o teto | tests.test_forge_tamanho.Funcoes.test_motivo_escondido_em_comentario_html_nao_conta | comentário fechado, sem fechamento, motivo só comentado | passou (vermelho na base e098df6c) |
| E1.715: a linha impressa pela catraca é a visível | tests.test_catraca.TamanhoNoTextoDoPr.test_motivo_em_comentario_html_barra_e_o_visivel_imprime_a_linha_lida | comentário antes da linha visível | passou (vermelho na base e098df6c) |

## Vermelho (base e098df6c)
```
vermelho: base=e098df6c1f41 head=80270cb0048b módulos=test_forge_tamanho,test_catraca (restrito por --modulos)
revertidos à base: bin/forge_tamanho.py, changelog.d/v049-teto-motivo-visivel.md, tests/catraca.py
tests.test_catraca.TamanhoNoTextoDoPr.test_motivo_em_comentario_html_barra_e_o_visivel_imprime_a_linha_lida · H=ok · B=falha · prova (asserção)
tests.test_forge_tamanho.Funcoes.test_motivo_escondido_em_comentario_html_nao_conta · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=570; prova (asserção)=2
```
Saída 0.

## Mutantes (spec eb49ac70dafac643290226b71bdd4329b438b2c69adff82b86088dfd5ebf4ca5, --processos 1)
```
TMV-M1 · morreu · bin/forge_tamanho.py:74
TMV-M2 · morreu · bin/forge_tamanho.py:16
TMV-M3 · morreu · bin/forge_tamanho.py:76
TMV-M4 · morreu · bin/forge_tamanho.py:81
```
A lista cobre as linhas de guarda do diff; a condição que saiu da catraca está isenta com motivo na spec.

## Bordas sondadas (tem_motivo, total 180)
- comentário aninhado: True (correto, o HTML fecha no primeiro fim de comentário).
- comentário e motivo em bloco de código: sem defeito; motivo visível passa, o escondido barra (conservador).
- motivo em várias linhas: False (conservador, comportamento anterior ao diff).
- entidades HTML: lacuna, A1.
Sem teste novo exigido; nenhuma borda é defeito do diff.

## CI
O `gh pr checks 1281` no head 80270cb0 está verde. Ficam pendentes só os checks `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo.
