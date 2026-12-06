---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teto-motivo-visivel
commit: a62a6dd60bb7a472a7bf3de390f866c18910fd59
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049 teto com motivo visível (E1.728, PR 1281)

- ci: a62a6dd60bb7a472a7bf3de390f866c18910fd59 verde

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

## Revalidação das voltas 1 e 2 (delta 80270cb0..a62a6dd6, forge-check parecer delta)
Fecha o A1 anterior (motivo só de entidade ou tag HTML): `tem_motivo` devolve False para `&nbsp;`, `<br>`, U+200B, `&#8203;` e `[](#)` (sondado no head), e o teste `test_motivo_vazio_para_o_leitor_nao_conta` o guarda. Sem achado aberto.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do QA e S6 a S9: motivo sem letra visível não libera o teto | Funcoes.test_motivo_vazio_para_o_leitor_nao_conta | entidade, tag, U+200B, hangul em branco, âncora e imagem sem texto, pontuação; motivo real passa | vermelho na base, verde no head |
| S1 a S5: o que o render esconde não libera o teto | Funcoes.test_motivo_que_o_render_esconde_nao_conta | título e rótulo de definição, `<?`, `<!X`, CDATA, atributo de tag, com e sem fechamento | vermelho na base, verde no head |
| A1 do review: abertura de HTML em código inline é texto | Funcoes.test_abertura_de_html_em_codigo_inline_e_texto | crases não atravessam linha | vermelho na base, verde no head |
| E1.715 (anterior) | Funcoes.test_motivo_escondido_em_comentario_html_nao_conta | comentário com e sem fechamento | vermelho na base, verde no head |

## Vermelho (base e098df6c, head a62a6dd6)
```
vermelho: base=e098df6c1f41 head=a62a6dd60bb7 módulos=test_forge_tamanho (restrito por --modulos)
revertidos à base: bin/forge_tamanho.py, changelog.d/v049-teto-motivo-visivel.md, docs/qa/v049-teto-motivo-visivel.md, docs/reviews/v049-teto-motivo-visivel.md, docs/security/v049-teto-motivo-visivel.md, tests/catraca.py
tests.test_forge_tamanho.Funcoes.test_abertura_de_html_em_codigo_inline_e_texto · H=ok · B=falha · prova (asserção)
tests.test_forge_tamanho.Funcoes.test_motivo_escondido_em_comentario_html_nao_conta · H=ok · B=falha · prova (asserção)
tests.test_forge_tamanho.Funcoes.test_motivo_que_o_render_esconde_nao_conta · H=ok · B=falha · prova (asserção)
tests.test_forge_tamanho.Funcoes.test_motivo_vazio_para_o_leitor_nao_conta · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=49; prova (asserção)=4
```
Saída 0. Com `test_catraca` junto: prova (asserção)=5 (o quinto é o teste da catraca da rodada anterior).

## Mutantes (specs v049-teto-motivo-visivel.json e -2.json, --processos 1)
```
TMV-M1 · morreu · bin/forge_tamanho.py:99
TMV-M2 · morreu · bin/forge_tamanho.py:21
TMV-M3 · morreu · bin/forge_tamanho.py:100
TMV-M4 · morreu · bin/forge_tamanho.py:105
TMV-M9 · morreu · bin/forge_tamanho.py:22
TMV-M10 · morreu · bin/forge_tamanho.py:23
TMV-M11 · morreu · bin/forge_tamanho.py:24
TMV-M12 · morreu · bin/forge_tamanho.py:25
TMV-M13 · morreu · bin/forge_tamanho.py:26
TMV-M14 · morreu · bin/forge_tamanho.py:27
TMV-M15 · morreu · bin/forge_tamanho.py:28
TMV-M17 · morreu · bin/forge_tamanho.py:92
```
Saída 0. Os ids TMV-M5 a M8 e M16 não existem nas specs (numeração com falhas; M9 a M15 e M17 estão todos na spec -2). As specs editadas no delta, rodadas com `--base 80270cb0` (uma chamada por pedido): v0474-h1-ferramenta M3 a M7 e M17 mortos; v048-f5-tamanho-resto M1 a M6 mortos (M3 e M17 com `(erro)` sob o mutante, que conta como morte com o controle verde). `--cobertura --base 80270cb0` lista as linhas 92 e 100 como cobertas, sem linha de guarda sem mutante.

## CI
`gh pr checks 1281` no head a62a6dd6 (headRefOid do PR igual): tudo verde. Ficam pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
