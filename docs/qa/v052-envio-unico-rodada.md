---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-rodada
commit: ad843b17c0460349a3cf1cf15af5cf956c87bb06
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: envio único por rodada, volta 1 (v052 E900.1327)

Aprovado. A1 e A2 da rodada anterior (head `77dbcff253ae0f5eb7eaea2a137202cdc8a9b6d4`) fecharam. Escopo: o que o `forge-check parecer delta` deste arquivo lista desde aquele head, sem o que veio da base.

afrouxamento real: não. A junção passa a dispensar a cópia do parecer herdado só quando o texto da branch é o publicado, sem mudança local, e o `parecer delta` diz `revalida: não`; a conferência do merge não mudou, e o risco é a junção enviar sem um papel que ela mesma lê como válido.

Comentário sobre o CI do head, lido por `gh pr checks 2032`: suíte (10 partes), mutação (3 specs do diff, entre elas `tests/mutantes/v052-envio-unico-rodada.json`) e demais checks verdes; pendentes só os que esperam o parecer (`bateria`) e o rótulo (`catraca`).

- ci: ad843b17c0460349a3cf1cf15af5cf956c87bb06 verde

## Achados anteriores
- A1, fechado: volta com um papel e com dois papéis sai por `forge-enviar-pareceres`, sem envio à mão.
- A2, fechado: nas pastas com nome da branch, `docs/qa/`, sem pasta e na raiz, a recusa traz `use .forge/pareceres/<pedido>/qa.md` com o pedido do frontmatter.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 três cópias, um envio, três linhas | CT-01 (rodada 1 de cada cenário) | 3 pareceres | passou |
| CA-2 a conferência da entrega aceita as linhas | CT-02 (rodada anterior) | etapas | fora do delta |
| CA-3 falta um dos três | CT-09 a CT-12 | herdado que não vale | passou |
| CA-4 parecer feito em outro head | módulo afetado | head diferente | passou |
| CA-5 pasta errada: a recusa diz o caminho certo | CT-13 | 4 caminhos; fora da raiz não lê | passou |
| CA-6 volta parcial sem envio à mão | CT-14, CT-15 | 1 e 2 papéis | passou |
| CA-7 parecer sozinho sai pelo mesmo comando | CT-14 | 1 cópia | passou |
| CA-8 o que o brief diz das sondas | CT-08 (rodada anterior) | texto livre | fora do delta |

## Cenários e resultado real
Repositório de teste local, `gh` falso, projeto com os três pareceres exigidos, `forge-check parecer publicar` e `forge-enviar-pareceres` do head. Toda recusa abaixo deixou o remoto no head da raiz.

- CT-01: três cópias, um envio, três linhas `parecer conferido`, `fim=ok pareceres=3 envios=1`.
- CT-14: QA reprovado, volta só do QA sem código novo: review e segurança herdados, `fim=ok pareceres=1 envios=1`.
- CT-15: conserto só em teste, `delta` da segurança `revalida: não`: review e QA saem juntos, `fim=ok pareceres=2 envios=1`.
- CT-09: segurança reprovada e herdada: `falta o commit de: parecer-seguranca; nada foi enviado`.
- CT-10: conserto em `bin/` (`revalida: sim`): mesma recusa.
- CT-11: texto do documento herdado trocado em commit: mesma recusa.
- CT-12: documento herdado com mudança sem commit: mesma recusa.
- CT-13: os quatro caminhos errados recebem o caminho certo.

## Testes, vermelho e mutação
- `python3 -m unittest tests.test_pareceres_envio_unico`: 42 testes, OK.
- Os de recusa do `publicar` e `tests.test_brief_envio_do_parecer`: 7 testes, OK.
- Vermelho contra `77dbcff253ae0f5eb7eaea2a137202cdc8a9b6d4`, à mão (cópia da base com os dois arquivos de teste do head), porque o `forge-testes --vermelho` do módulo não coube em 170 s e foi interrompido: 5 testes novos, `FAILED (failures=5)`, sendo `test_parecer_herdado_que_segue_valendo_nao_falta` (`falta o commit de: parecer-seguranca; nada foi enviado`) e 4 subcasos de `test_recusa_fora_da_forma_diz_o_caminho_certo` (saía `.forge/pareceres/<pedido>/<tipo>.md`). Os de recusa do herdado e de fora da raiz passam na base: guardam o conserto, e quem os prova é a mutação do CI.
- `forge-mutante --cobertura --base 77dbcff253ae0f5eb7eaea2a137202cdc8a9b6d4`: nenhuma condição sem mutante declarado.
- Acessibilidade e E2E de tela: não se aplicam (ferramenta de linha de comando).
