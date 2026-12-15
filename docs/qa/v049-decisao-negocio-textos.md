---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-textos
commit: c5275823ab4f2d598e0f0673917fd6190e3f8c21
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049, decisão de negócio só com o dono, corte 1 (PR 1505), revalidação da volta

Etapa E1.2317. Revalidação só do delta da volta E1.2300 (c5275823, 5 arquivos), contra os achados do meu parecer anterior (b51062d3): A1, A3 e A4 resolvidos; A2 era do parecer de review e o CI do head o confirma corrigido. O `forge-check parecer delta` lista no domínio: R-REVIEW, R-SEGURANCA, autor-ate-o-merge, `tests/evals/test_erros_por_papel.py` e `tests/test_achado_teto_doc.py`; nada mais se releu.

## Critério → teste → resultado
| Achado anterior | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: R-REVIEW sem a condição "sem decisão do dono" | eval `NegocioComoRecomendadoNoReview.test_tech_lead_pergunta_negocio_em_vez_de_abrir_cartao` (agora `assertRegex` na linha do `(negocio)`) | a condição na mesma linha do `(negocio)` e do `bloqueante` | resolvido; falha na base, passa no head |
| A3: eval que fixa a frase de R-SEGURANCA | `PrivacidadeSemAtaqueNaSeguranca.test_seguranca_pergunta_privacidade_sem_ataque` ("Sugestão de privacidade sem ataque: `(negocio)` (`R-REVIEW`).") | só a sugestão vira pergunta | resolvido; falha na base, passa no head |
| A4: autor-ate-o-merge ainda manda review/QA a cartão | `RecomendadoViraCartao.test_cada_texto_que_decide_a_volta_traz_a_regra` (chave nova em CARTAO) e `test_o_brief_de_volta_inclui_so_o_recomendado_da_seguranca` (`assertNotIn` do texto antigo) | texto antigo ausente, `R-REVIEW (META85)` presente | resolvido; os dois falham na base, passam no head |

## Vermelho antes do verde
`bin/forge-testes --vermelho b51062d3bd5bcc73e611ee219bc913efa1b1b912 --modulos tests.evals.test_erros_por_papel,tests.test_achado_teto_doc`: rc=0. Saída: `vermelho: base=b51062d3bd5b head=0004a263a268 módulos=evals.test_erros_por_papel,test_achado_teto_doc (restrito por --modulos)`; `contagem: não prova (passa na base)=34; prova (asserção)=4`. Os 4 que provam, e nenhum cai no head: `NegocioComoRecomendadoNoReview.test_tech_lead_pergunta_negocio_em_vez_de_abrir_cartao`, `PrivacidadeSemAtaqueNaSeguranca.test_seguranca_pergunta_privacidade_sem_ataque`, `RecomendadoViraCartao.test_cada_texto_que_decide_a_volta_traz_a_regra`, `RecomendadoViraCartao.test_o_brief_de_volta_inclui_so_o_recomendado_da_seguranca`.

## Mutação no diff (à mão, cópia descartável do head; a spec v048-nucleo-texto não mudou)
- R-REVIEW sem "sem decisão do dono" na linha do `(negocio)`: `test_erros_por_papel.py` cai (`FAILED (failures=1, expected failures=3)`). É a lacuna que o A1 abriu: antes, 26 evals ficavam OK.
- R-SEGURANCA com "Privacidade" no lugar de "Sugestão de privacidade": cai (`failures=2`: os mutantes ficaram acumulados na cópia, então o segundo caso é este).
- autor-ate-o-merge com o texto antigo "viram cartão depois do merge": `tests/test_achado_teto_doc.py` cai em 2 testes. Sem sobrevivente.

O `assertRegex` usa `.` (não passa da quebra de linha), então a condição tem de estar na mesma linha do `(negocio)`; o `if` anterior que o review apontou não existe mais no diff.

## Os tetos de caracteres
A volta tirou "(dono, 28/11)" e "também" de R-SEGURANCA e "da implementação" de R-REVIEW para caber nos tetos sem subi-los. Conferi o diff: nenhuma obrigação some, a decisão do dono segue guardada pelo teste `NAO_EXPLORAVEL` e a regra de R-SEGURANCA mantém "classe C o pede". Sem skip e sem teste enfraquecido no diff.

## CI
Run do `commit:` (c5275823): vermelho só em `suíte (python 3.12, parte 3/10)` e `bateria`, por AntiDuplicacao no parecer de review daquele head (o achado A2 do QA anterior, do review). O descendente 0004a263 só difere de c5275823 em `docs/reviews/v049-decisao-negocio-textos.md` (corrige o parecer) e tem o run `CI` concluído com sucesso: as 10 partes da suíte, mutação (lista e specs do diff), instalação, python 3.14 e passos verdes. Fora de `bateria (pareceres)`, `bateria` e `catraca` só falha `catraca (conferência)`, que espera o rótulo `afrouxa-regra` do dono para R-SEGURANCA (pedido no corpo do PR; decisão do dono de 2026-12-14 23:38), não é defeito.

- ci: c5275823ab4f2d598e0f0673917fd6190e3f8c21 verde via 0004a263a26866edda40dae9eb0bf5c416252e92

## Parecer
Aprovado no delta: os três achados da volta (A1, A3, A4) estão resolvidos com teste que falha sem o texto e passa com ele, e nenhum mutante sobrevive. O que fica pendente não é do QA: o rótulo do dono para o `afrouxa-regra`.
