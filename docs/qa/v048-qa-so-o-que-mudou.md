---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-qa-so-o-que-mudou
commit: b322e11e3357f49b47e09cb49c4d7693d25e0158
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 (QA olha só o que mudou, PR 1087, E14.963)

- ci: b322e11e3357f49b47e09cb49c4d7693d25e0158 verde

Escopo: diff contra a develop (`agents/qa-engineer.md`, `tests/config.json`, `tests/test_forge_mutante.py`, fragmento de changelog). Sem critérios `CA-n` (pedido de texto de agente); a obrigação é `R-QA`.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O invariante prende a frase nova | `test_forge.RegrasInviolaveis.test_trechos_obrigatorios` | frase ausente no agente | ok; mutante (frase trocada por "a 1.ª rodada lista tudo" numa cópia) derruba o teste com `Regex didn't match` |
| Invariante com regra e porquê (R-QA) | `RegrasInviolaveis.test_invariante_traz_regra_e_porque...` | n/a | ok |
| Regras de QA do agente seguem presentes | mesmo teste; os 9 trechos do agente casam por regex | trecho some | ok, 9/9 |
| Âncora do passo 5 por número | `test_forge_mutante.TextoQueMandaUsarAFerramenta` (3) | ordem vermelho/mutante antes do passo 5 | ok |
| Testes de regra alcançados | `test_reval_delta` (10), `test_parecer_conteudo` (22), `test_jarvis_nucleo` (46), `test_agentes_hash_brief` (48) | n/a | ok |

## Regra que sumiu ou afrouxou
Diff do agente lido linha a linha: preservados `R-QA`, suíte só no CI e check-run `bateria`, vermelho antes do verde, mutação, frontmatter, envio do parecer, achados, `forge-mutante`, oráculo, `R-SEGURANCA`, `R-CONFORMIDADE`. Mudanças: "Revalidação:" virou "O que mudou:" com a 1.ª rodada limitada ao diff e aos testes de regra alcançados (o pedido); "de ponta a ponta" virou "E2E"; "envie pronto" virou "envie". Uma frase some sem substituto (A1).

## Vermelho antes do verde
`bin/forge-testes --vermelho origin/develop --modulos test_forge_mutante`: `contagem: não prova (passa na base)=161` e `nenhum teste prova a mudança.` Esperado: a mudança no teste é só tolerância de âncora (o teste antigo ainda passa na base); quem prova a frase nova é o invariante, visto cair pela mutação acima. Não bloqueia.

## CI
`gh pr checks 1087` no head b322e11e: runs 46578863822 e 46578928786 (headSha b322e11e) concluídos `success`: suítes 1 a 5, instalação, verificações longas, teto de pulados, catraca, pareceres. `bateria (espera parecer)` esperava o parecer. Os runs seguintes são de commits de parecer (review e segurança).

## Achados
- A1 (recomendado) agents/qa-engineer.md:15 · a frase "Local, rode seus cenários." saiu do passo 4 sem substituto; sem ela o limite do que roda à mão fica só no brief. Devolver a frase ou ancorar com invariante.
