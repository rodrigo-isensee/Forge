---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-textos
commit: b51062d3bd5bcc73e611ee219bc913efa1b1b912
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049, decisão de negócio só com o dono, corte 1 (PR 1505)

Etapa E1.2289. Diff de 19fda473 a b51062d3 (texto de regras, agentes e skills, 3 casos de eval, 2 testes mudados, 1 spec de mutantes); a cópia de revisão está no head 0c0bf388, que só soma os pareceres de segurança e de review. Sem código de ferramenta ou hook, nem critério `CA-n` de UX: as obrigações são a decisão do dono de 2026-12-14 23:38 e o desenho (seções 3.1 a 3.5), conferidas no texto.

## Achados
- A1 (bloqueante) docs/regras/R-REVIEW.md:15 · Confirmo o A1 do review: falta "sem decisão do dono"; lida ao pé da letra a regra reprova todo diff que faz negócio já decidido. Apagada a cláusula inteira numa cópia, os 26 evals seguem OK: nenhum caso pega.
- A2 (bloqueante) docs/reviews/v049-decisao-negocio-textos.md:25 · O parecer copia a lista fechada de R-DECISAO e derruba AntiDuplicacao.test_regra_so_na_fonte: "teto de pulados" vermelho no head 0c0bf388 (run 49464732882). Cite só o ID e o número da linha.
- A3 (recomendado) tests/evals/test_erros_por_papel.py:318 · Caso que falta: assertar em R-REVIEW "sem decisão do dono" na linha do `(negocio)` e em R-SEGURANCA "Sugestão de privacidade"; hoje o eval fixa o texto errado de R-SEGURANCA (muda a regra, falha o eval).
- A4 (recomendado) skills/briefs-e-conferencia/autor-ate-o-merge.md:10 · Confirmo o A3 do review: a linha 10 ainda diz que a de review e a de QA viram cartão; é o texto que o dono mandou tirar. Citar R-REVIEW e trocar a chave em CARTAO (tests/test_achado_teto_doc.py).

## Confirmo ou contesto os achados das outras revisões
| Achado | Veredito | Evidência |
|---|---|---|
| Segurança A1 (recomendado, R-SEGURANCA:15) | confirmo | A frase cobre também a mudança já no diff; a decisão do dono é só da sugestão. Com a frase alterada em cópia, o eval cai: ele fixa o texto atual. |
| Review A1 (bloqueante, R-REVIEW:15) | confirmo, bloqueante | R-REVIEW.md:15 traz só "já no diff, `bloqueante`" sem a condição do desenho (3.2: "Se o diff já faz a mudança sem decisão, prende o merge"). Defeito de texto provado por leitura e pela cópia mutada. |
| Review A2 (recomendado) | confirmo | É o A1 da segurança; entra na mesma volta, com o eval de A3. |
| Review A3 (recomendado) | confirmo | autor-ate-o-merge.md:10 ainda tem o destino do recomendado; a regra só em R-REVIEW (o desenho a deixa só ali). Recomendado: não é defeito de comportamento. |
| (novo) CI do head | acho a mais | O parecer de review quebra o teste de anti-duplicação (A2 acima); no b51062d3 o CI estava verde. |

## Cenários: obrigação, teste, resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Lista fechada do que é de negócio, com "na dúvida, é" (R-DECISAO, decisão do dono) | eval `PrivacidadeSemAtaqueNaSeguranca.test_lista_fechada_de_negocio_tem_os_quatro_itens` | os 4 itens e a frase da dúvida | passa; falha na base (prova) |
| Tech-lead e QA levam negócio ao dono, não ao cartão | evals `NegocioComoRecomendadoNoReview.test_tech_lead_pergunta_negocio_em_vez_de_abrir_cartao` e `NegocioComoBugNoQA.test_qa_pergunta_negocio_em_vez_de_abrir_cartao` | agente cita R-DECISAO, a classe e não traz o texto antigo; a regra cita a classe | passam; falham na base (provam) |
| Segurança: privacidade sem ataque vira pergunta | eval `PrivacidadeSemAtaqueNaSeguranca.test_seguranca_pergunta_privacidade_sem_ataque` | frase exata de R-SEGURANCA | passa; fixa o texto que A3 manda trocar |
| Pergunta de negocio fica em `## Negócio` e não quebra o parecer aprovado | evals `test_bloco_negocio_nao_quebra_o_parecer_aprovado`, `test_controle_negocio_dentro_de_achados_ainda_e_formato_invalido`, `test_pergunta_de_negocio_sozinha_nao_reprova`, `test_controle_bloqueante_tecnico_reprova` | negocio dentro de `## Achados` é recusado; reprovado só com pergunta é recusado; bloqueante técnico reprova | passam na base e no head (são controles do que a ferramenta faz hoje, sem texto novo: não precisam falhar na base) |
| Mudança de negócio já no diff, sem decisão, prende o merge | nenhum | condição "sem decisão do dono" | sem teste: é o A1 e o A3 |
| Destino do recomendado só em R-REVIEW; agentes citam | `test_o_tech_lead_e_o_qa_mandam_o_recomendado_a_regra` (renomeado) e `test_cada_texto_que_decide_a_volta_traz_a_regra` | texto novo presente e o antigo ausente (`assertNotIn`) | passam; falham na base |

Os 3 casos de eval novos são `NegocioComoRecomendadoNoReview`, `NegocioComoBugNoQA` e `PrivacidadeSemAtaqueNaSeguranca`. Quatro dos oito testes de eval dependem de texto novo e provam; os outros quatro são controles (sem texto novo, passam na base). Neutros: `app/painel.py` e "total por pessoa", sem nome de projeto.

## Os evals pegariam o A1 do review?
Não. Os três casos só assertam que `(negocio)` aparece em R-REVIEW, R-QA e nos agentes. Prova: numa cópia do head, apaguei de R-REVIEW.md:15 o trecho "já no diff, `bloqueante`" inteiro e rodei `python3 -I tests/evals/test_erros_por_papel.py`: `Ran 26 tests ... OK (expected failures=3)`. O caso que falta (A3): na linha do `(negocio)` de R-REVIEW, assertar "sem decisão do dono" e "`bloqueante`" juntos, e, em R-SEGURANCA, "Sugestão de privacidade sem ataque". Esse caso falha hoje e passa com a correção do A1.

## Vermelho antes do verde (base 19fda473, head 0c0bf388)
`bin/forge-testes --vermelho 19fda47363bdc1ff84245b74bfcec49d2cb2d41e --modulos tests.evals.test_erros_por_papel,tests.test_achado_teto_doc,tests.test_jarvis_nucleo`: rc=0; abre com `vermelho: 3 módulos em duas cópias, em série`; contagem `não prova (passa na base)=77; prova (asserção)=8`. Os 8 que provam: 4 evals acima (lista, tech-lead, qa, segurança), `test_o_tech_lead_e_o_qa_mandam_o_recomendado_a_regra`, `test_cada_texto_que_decide_a_volta_traz_a_regra`, `test_o_passo_6_do_jarvis_separa_review_e_qa_da_seguranca` e `test_o_recomendado_de_seguranca_nao_exploravel_so_pega_carona`.

## Mutantes (spec tests/mutantes/v048-nucleo-texto.json)
`bin/forge-mutante tests/mutantes/v048-nucleo-texto.json`: `pedido=v048 rev=0c0bf388814d spec=556b94bf...`, sete linhas `morreu` (as guardas em R-REVIEW.md:12 e :14, tech-lead.md:19 e :28, qa-engineer.md:20, jarvis.md:34, trabalho-em-paralelo/SKILL.md:14), rc=0, nenhum sobrevivente. Os ids só foram renomeados (prefixo novo) e dois mutantes trocaram de trecho com o teste renomeado; o CI "mutação (specs do diff)" confere verde no b51062d3. Não há guarda de código mudada (nenhuma condição Python): `--cobertura` não se aplica. Lacuna que os mutantes não cobrem: as linhas novas de R-REVIEW:15 e R-SEGURANCA:15 não têm mutante nem teste de condição (A3).

## Os dois valores esperados que a catraca pede para conferir
- `test_o_passo_6_do_jarvis_separa_review_e_qa_da_seguranca` (tests/test_achado_teto_doc.py): confirmo. O esperado passa a ser "o recomendado segue `R-REVIEW` e `R-SEGURANCA`", e o texto antigo ganha `assertNotIn`; o passo 6 (agents/jarvis.md:32) traz essa frase. Não afrouxa: a separação de destino (review e QA cartão, segurança volta) continua guardada pelo dicionário `CARTAO` nas regras.
- `test_o_recomendado_de_seguranca_nao_exploravel_so_pega_carona` (tests/test_jarvis_nucleo.py): confirmo. Cita as duas regras no passo 6 e confere o "não explorável ... vira cartão" em R-SEGURANCA.md, onde o texto segue igual; falha na base (prova).

## CI e testes afetados
- Head 0c0bf388: `gh pr checks 1505` tem verdes todos os checks de suíte (10 partes), mutação (lista e specs do diff), instalação, python 3.14 e passos; vermelhos: `teto de pulados (python 3.12)` (A2) e os que esperam parecer ou rótulo (`bateria`, `bateria (pareceres)`, `catraca`, `catraca (conferência)`, esta só pelos 2 valores acima, conferidos).
- No Revisar-sha, o run 49460717203 está todo verde, e o `teto de pulados` passou.
- Rodei à mão só os afetados: os 3 módulos do vermelho no head (verdes) e a spec de mutantes.

- ci: b51062d3bd5bcc73e611ee219bc913efa1b1b912 verde

## Parecer
Reprovado: A1 (regra sem a condição, e nenhum eval a guarda) e A2 (o parecer de review quebra a anti-duplicação no CI do head). A volta é curta: uma frase em R-REVIEW, a frase de R-SEGURANCA, o caso de eval do A3 e o reparo do parecer de review. O resto do corte 1 confere com a decisão do dono e com o desenho, e os evals são neutros e sem skip.
