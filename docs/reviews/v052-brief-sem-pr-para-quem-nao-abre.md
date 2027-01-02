---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-brief-sem-pr-para-quem-nao-abre
commit: 0ffc960ef37b2b73047636bd8c5f5442593af14f
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, PR 2114 (E900.1877, parecer da E900.1912)

## Achados
- A1 (recomendado) bin/forge-check:12389 · O brief de review e de QA sem PR ainda manda pedir "ao autor o PR em rascunho" (`SEM_PR_NO_PORTAO`), e o autor pode ser papel que o hook não deixa abrir. Troque por pedir ao tech-lead.
- A2 (recomendado) bin/forge-check:12323 · JSON válido com forma errada: `acoes` ou `pr_criar` nulo derruba o gerador com exceção, e `pr_criar` em texto ainda dá a ordem ao tech-lead, caso em que o hook recusa a todos (`politica_valida`). Trate a forma errada como ilegível.

## Parecer
Aprovado. O brief de código só manda abrir o PR a quem a política do hook deixa; os outros papéis recebem que o envio da branch é deles e que quem abre é o tech-lead. É um comportamento só, dentro do teto de tamanho.

afrouxamento real: não. Nenhuma recusa, trava ou prova sai. As provas pedidas são as mesmas para todo papel, a política e o hook não mudam, e a mudança só tira uma ordem que o hook recusava.

### As perguntas do brief
**1. A frase segue a política, sem segunda lista, e a ilegível cai no lado da recusa?** Sim, com a ressalva do A2.
- **Fonte:** `frases_do_pr` lê `pr_criar` e o mapa de papéis de `hooks/conformidade.json`, pelas funções que o `forge-check` já tinha. O nome "tech-lead" está fixo no texto das frases, não na decisão, e um teste cai se a política mudar.
- **Ilegível:** com o arquivo ausente, o JSON quebrado ou o topo que não é objeto, nenhum papel recebe a ordem, nem o tech-lead. Brief sem destino também não a recebe.
- **Por que o A2 não bloqueia:** pede uma política malformada no próprio plugin, com a qual o hook já recusa tudo; o gerador não libera nada.

**2. Todo lugar do brief que manda abrir PR passa pelas duas frases?** No brief de autor, sim: a prova da descrição do PR (etapas `codigo` e `pr`, com e sem branch) e a prova do CI. Ficou de fora a linha dos portões sem PR (A1), que é pedido ao revisor e não ordem de abrir; por isso não bloqueia. O aviso de prova pendente até o PR abrir é neutro e serve aos dois casos.

**3. O valor esperado trocado prova o mesmo para quem abre?** Sim. O teste passou a gerar o brief para o tech-lead e segue exigindo a ordem de abrir exatamente uma vez, nos três estados do PR. Ganhou a contagem das outras três frases: a de criar o PR uma vez, as de quem não abre nenhuma. Os papéis que antes recebiam a ordem têm teste próprio.

**4. O brief ao tech-lead mudou?** Não. Comparei as duas linhas de prova geradas pela base e pelo head: são iguais para o tech-lead e diferentes para o devops, como o item pede.

### Provas
- Mutação, lida do registro do CI do PR: os 5 mutantes de `tests/mutantes/v052-brief-sem-pr-para-quem-nao-abre.json` morreram. Não rodei mutação aqui.
- `python3 -m unittest tests.test_brief_rascunho_primeiro_commit tests.test_pre_envio_brief tests.test_brief_gerar_pq_literal` na cópia de revisão: 59 testes, `OK`.
- Forma da política: chamei `frases_do_pr` com oito versões do arquivo, entre elas ausente, quebrado, lista no topo e os casos do A2.
- `gh pr checks 2114`: tudo verde no head, menos os dois status que esperam o parecer e o rótulo. Os `skipping` são os jobs só do push na develop e a cobertura informativa.

- ci: 0ffc960ef37b2b73047636bd8c5f5442593af14f verde
