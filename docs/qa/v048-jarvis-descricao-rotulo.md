---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-jarvis-descricao-rotulo
commit: 66e91580ec060b1c4b6362174dd2df51ed97fbd1
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: textos do Jarvis, decisões A e B do dono de 28/11 (E13.50)

Código testado: b731d978 (cópia própria de revisão, sem escrever na branch). O head do PR #972 andou só com pareceres (docs/reviews/, docs/security/); o run do b731d978 foi cancelado pelo envio deles (G3.7).

- ci: b731d9784f5dc10fea81dfbdaf31f3a5d89f8534 verde via c9cea199177783cdae436dc517e65124bb2aa909

## Execução
- Diff contra a base a197185: agents/jarvis.md, 3 arquivos de skills/briefs-e-conferencia/, tests/config.json, fragmento de changelog. Sem código, hook nem bin: não é pedido de controle, sem mutantes declarados (nada de bin/, hooks/, .githooks/, tests/catraca.py mudou).
- Local: `python3 -m unittest tests.test_orcamento_instrucao tests.test_jarvis_nucleo` 53 testes, OK; `tests.test_forge.RegrasInviolaveis` e `Neutralidade` 6 testes, OK.
- Mutação nos invariantes novos (o teste de texto é o oráculo da mudança), cada uma na minha cópia, desfeita depois:
  - "Você não implementa código." trocado por "Você não implementa." → RegrasInviolaveis FAILED (1).
  - "descrição de PR, renovação de rótulo" apagado do "Faço eu" → FAILED (1).
  - "devolve na hora ao mesmo autor" trocado em autor-ate-o-merge.md → FAILED (1).
  Os três invariantes morrem sem o texto; a base não tinha o texto, então eles não passariam nela.
- Texto removido de agents/jarvis.md (frase "pedido × entregue ... a pessoa valida e faz o merge na main"): segue em skills/fluxo-do-pedido/SKILL.md e no invariante dela em tests/config.json; R-MAIN continua citada no agente. Sem perda de regra.
- Coerência: a única outra menção a "não implementa" está em conferencia-da-entrega.md, que cita a regra mudada; nenhum outro texto contradiz a decisão B. Descrição de PR e rótulo ficam nas condições de R-CONTRIB (o hook conformidade já bloqueia `gh pr edit --add-label afrouxa-regra` fora do dono, fixture contrib-pr-edit-rotulo-bloqueia); abrir e mesclar PR segue com o tech-lead.

## Critério → teste → resultado
| Critério (brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A: checks em 15 min, vermelho devolvido ao autor | invariantes "Checks em 15 min" (jarvis.md) e "até 15 minutos…"/"devolve na hora…" (autor-ate-o-merge.md), em RegrasInviolaveis | texto some ou perde prazo/destinatário | passou; mutação morreu |
| B: "não implementa código"; descrição e rótulo do Jarvis | invariantes "Você não implementa código.", "Faço eu (…)" e 5 trechos de conferencia-da-entrega.md | volta a "não implementa" amplo; Jarvis passa a abrir/mesclar PR | passou; mutação morreu |
| Orçamento de instrução do agente | test_orcamento_instrucao | teto de caracteres do jarvis.md | passou |
| Neutralidade | Neutralidade | termos de projeto | passou |
| Decisão C fora do escopo | n/a | n/a | não tocada no diff |

## Provas
- CI do PR #972 no head c9cea199 (descendente, diff só em docs/reviews/ e docs/security/): bateria (passos), (python 3.14), (verificações longas), instalação, árvore já provada, catraca, catraca (conferência) e suíte 1 a 5 de 5 verdes; `bateria (pareceres)` vermelha por esperar parecer (excluída pela regra).

## Revalidação do delta (volta E14.137, b731d978..66e91580)
Código testado: 66e91580 (cópia própria de revisão). Delta pelo `forge-check parecer delta`, sem o que veio da develop: bin/forge-testes (uma linha), changelog.d, docs/visao-geral.md, autor-ate-o-merge.md, conferencia-da-entrega.md, tests/config.json, tests/test_jarvis_rotulo_pelo_dono.py. Não é pedido de controle (em bin/ só mudou a lista de leitores de texto), sem mutantes declarados.

- ci: 66e91580ec060b1c4b6362174dd2df51ed97fbd1 verde
- Local: `python3 -m unittest tests.test_jarvis_rotulo_pelo_dono tests.test_orcamento_instrucao tests.test_jarvis_nucleo` 56 testes, OK; `tests.test_forge.RegrasInviolaveis` e `Neutralidade` 6 testes, OK.
- (1) A1 alto da segurança: a linha "Renovação do rótulo" exige decisão do dono que cite o head novo (sha), dada após ver o diff protegido; sem ela não renova e pergunta (`R-DECISAO`); o hook deixa de ser apresentado como barreira. Coberto por 3 testes novos e 2 invariantes novos.
- Mutação (cada uma na minha cópia, desfeita depois): "que cite o head novo do PR (sha)" trocado por "registrada" → teste novo e invariantes caem; "sem ela, não renova…" trocado por "sem ela, renova" → ambos caem; a barreira trocada de volta por "o hook `conformidade` confere a conta" → o teste novo cai (o invariante não cobre essa frase; o teste cobre); apontador em SKILL.md removido → o teste novo cai. Quatro mutantes mortos.
- Vermelho antes do verde: com conferencia-da-entrega.md do head anterior (b731d978) o módulo novo falha (2 falhas); no head, passa.
- (2) agents/jarvis.md: `git diff b731d978 66e91580 -- agents/jarvis.md` vazio, ou seja, texto aprovado; orçamento de instrução passou.
- (3) Recomendados do review: A1 (docs/visao-geral.md) e A2 (autor-ate-o-merge.md, pendente aos 15 min segue no laço sem teto da regra 6 de `esperar-estado`) aplicados no texto.
- (4) bin/forge-testes: o módulo novo entra em LEITORES_DE_TEXTO (uma linha, fora do brief original, necessária ao CI; o CI do head passou com ela).
- (5) Merge da develop sem conflito: fora do domínio do QA, sem achado.

| Critério (brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: renovação só com decisão que cite o head | test_exige_decisao_que_cite_o_head; invariantes novos | exigência some ou perde o sha | passou; mutação morreu |
| A1: hook não é barreira | test_hook_nao_aparece_como_barreira | texto volta a vender o hook | passou; mutação morreu |
| Condição fora do núcleo, apontada pela skill | test_skill_aponta_a_condicao; test_orcamento_instrucao | teto de frase e caracteres do jarvis.md | passou; mutação morreu |
| Recomendados A1/A2 do review | leitura do diff | n/a | aplicados |

CI do head 66e91580 (PR #972, `gh pr checks`): bateria (passos), (python 3.14), (verificações longas), instalação, árvore já provada, teto de pulados, catraca, catraca (conferência) e suíte 1 a 5 de 5 verdes; `bateria (pareceres)` e `bateria (espera parecer)` fora da regra.
