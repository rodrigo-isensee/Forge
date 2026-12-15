---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-textos
commit: b51062d3bd5bcc73e611ee219bc913efa1b1b912
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049, decisão de negócio só com o dono, corte 1 (PR 1505)

Etapa E1.2288. Revisei o diff inteiro de 19fda473 a b51062d3: 2 commits, 18 arquivos, com texto de regras, agentes e skills, eval, dois testes e uma spec de mutantes. Não há código de ferramenta nem de hook, então o código conta 0 linhas no teto H1. A instância que revisa não é a autora (E1.2269 e E1.2284).

## Achados
- A1 (bloqueante) docs/regras/R-REVIEW.md:15 · "já no diff, `bloqueante`" sai sem "sem decisão do dono". O desenho (3.2) e o corpo do PR põem essa condição. Lida ao pé da letra, a regra reprova todo diff de projeto que faz uma mudança de negócio que o dono decidiu. Corrigir para "já no diff sem decisão do dono, `bloqueante`".
- A2 (recomendado) docs/regras/R-SEGURANCA.md:15 · Confirmo o A1 da segurança: escrever "Sugestão de privacidade sem ataque: `(negocio)`", que é o limite da decisão do dono, e fixar esse texto no eval (tests/evals/test_erros_por_papel.py:318). Pode ir na mesma volta do A1.
- A3 (recomendado) skills/briefs-e-conferencia/autor-ate-o-merge.md:10 · Sobrou "a de review e a de QA viram cartão depois do merge", e o dono mandou tirar isso dos textos do time. O arquivo ficou fora da lista 3.5 do desenho. Trocar por uma citação de `R-REVIEW` e atualizar a chave dele em `CARTAO` (tests/test_achado_teto_doc.py).

## Sondas

## Parecer
Reprovado por um só bloqueante (A1). A correção é uma frase e cabe numa volta, junto com o A2. O resto do corte 1 confere com o pedido (E1.2269) e com as decisões do dono de 2026-12-14 23:38.

- **Lista fechada (R-DECISAO, `R-DECISAO.md:11`):** tem os quatro itens da seção 3.1 do desenho (quem vê o quê, o que aparece, dados pessoais, regra de cálculo). Na linha 20, "fato de negócio declarado" vira "negócio (na dúvida, é)", e o teste de bloqueante deixa de valer para negócio. Isso endurece a regra. O eval fixa os dois textos.
- **Classe `(negocio)`:** aparece em `R-REVIEW.md:15`, em `R-SEGURANCA.md:15` e em `R-QA.md`. Os agentes `tech-lead`, `qa-engineer`, `security-engineer`, `devops-engineer`, `ux-designer` e o `jarvis` (passo 6) citam `R-DECISAO` ou a classe. Os três evals checam isso por papel.
- **Remoções pedidas pelo dono:** "recomendado vira cartão" sai dos itens da seção 3.5: `tech-lead.md`, `qa-engineer.md`, `jarvis.md` (passo 6) e `trabalho-em-paralelo/SKILL.md`. Sai também a frase "Recomendado conta como médio" de `kanban-scrum/SKILL.md`. Em `devops-engineer.md` o autor foi além da lista, de acordo com a decisão, que vale para o time. A regra continua só em `R-REVIEW.md:14`, como o desenho manda. O único resto é o A3.
- **Invariantes:** `tests/config.json` está igual ao da base. Os 592 padrões de `invariantes` casam na árvore do head (0 ausentes, conferido por expressão regular sobre o checkout de b51062d3).
- **Dois valores esperados que a catraca pede para conferir (log do run 49460717271):**
  - `tests/test_achado_teto_doc.py::RecomendadoViraCartao.test_o_passo_6_do_jarvis_separa_review_e_qa_da_seguranca`: o esperado passa a ser "o recomendado segue `R-REVIEW` e `R-SEGURANCA`", com `assertNotIn` da frase antiga. Está correto: a decisão do dono tira do Jarvis o destino do recomendado, e a separação entre review/QA e segurança continua guardada em `R-REVIEW.md:14` e em `R-SEGURANCA.md:15` pelo dicionário `CARTAO`. O nome do teste ficou mais largo que o que ele confere agora, mas sem efeito.
  - `tests/test_jarvis_nucleo.py::VoltaRetomadaEAceiteEmParalelo.test_o_recomendado_de_seguranca_nao_exploravel_so_pega_carona`: o passo 6 cita as duas regras, e o "não explorável ... vira cartão" passa a ser conferido em `R-SEGURANCA.md:15`, onde o texto continua igual. Está correto: a decisão do dono de 28/11 segue guardada na regra.
  - O teste renomeado (`..._as_ideias` para `..._a_regra`) guarda o texto novo, com `assertNotIn` do antigo. Os mutantes da spec `tests/mutantes/v048-nucleo-texto.json` que trocavam a frase removida agora trocam "segue a regra", e o CI rodou a spec do diff com sucesso.
- **Escolhas do autor:**
  - Bloco `## Negócio` fora de `## Achados`: aprovo. A gramática de `## Achados` (`ACHADO` em `bin/forge-check`) só aceita `bloqueante|recomendado`, e o eval `test_controle_negocio_dentro_de_achados_ainda_e_formato_invalido` prova a recusa de hoje. O bloco separado mantém o parecer válido até o corte 3, que decide se a classe passa para `## Achados`.
  - Mudança de negócio no diff como `bloqueante` até o corte 3: aprovo a escolha. Sem ferramenta que prenda o merge pelo `(negocio)`, o bloqueante é o único caminho que existe hoje. Falta no texto a condição "sem decisão do dono" (A1).
- **Neutralidade:** o eval usa `app/painel.py` e "total por pessoa", sem nome de projeto. A regra `R-NEUTRO` é conferida pelo teste `Neutralidade` no CI verde.
- **Testes tocados, rodados à mão:** `tests.evals.test_erros_por_papel`, `tests.test_achado_teto_doc` e `tests.test_jarvis_nucleo` deram 88 testes OK (3 falhas esperadas, que já são marcadas assim). Não rodei a suíte inteira, que roda no CI.

- ci: b51062d3bd5bcc73e611ee219bc913efa1b1b912 verde
run 49460717203 (CI) todo verde, e2e de instalação incluso; a catraca (run 49460717271) está vermelha só pelo rótulo `afrouxa-regra`, que o dono põe depois das revisões.
