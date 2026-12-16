---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-p1
commit: 4047cc50992b4c774d8a525860e8b546b2ecadd6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049 (DECISAO-NEGOCIO-1, PR 1560, E1.2508)

Revisor distinto do autor (tech-lead-1295; autor tech-lead-1289). Cópia de leitura própria por `forge-copia clone`, no head 4047cc50. Escopo: o texto enxuto contra a seção 5 de `docs/kanban/decisao-de-negocio-passo1.md`, os cortes compensatórios nos agentes e o `skills/kanban-scrum/movimento.md`, fora da lista.

## Achados
- A1 (recomendado) templates/projeto/docs/reviews/_modelo.md:1 · A seção 5 pede que todo parecer traga, por achado, a resposta ao teste; os agentes dizem só "teste de negócio por achado" e os modelos de review, QA e segurança não têm lugar para a resposta "não". Sem esse lugar a resposta não fica gravada; só o sim (`(negocio)`) é medido. Cartão depois do merge.

## Parecer
Aprovado. O diff faz o que a etapa E1.2502 pede: só texto, nada em `bin/` nem `hooks/`, as quatro perguntas inteiras e um teste que cai sem elas.

**Texto enxuto contra a seção 5.**
- `skills/kanban-scrum/SKILL.md:78`: as quatro perguntas (a) a (d) estão literais. Também estão "por achado e recomendado", "sim ou dúvida", "sem cartão nem brief", "uma por vez, com recomendação" e o equivalente de "só com `DECISÃO DO DONO` volta ao fluxo" (não é despachado, juntado nem aceito). Saiu só "até existir trava", que cabe ao P2 (adiado) reescrever. Equivalente.
- `agents/jarvis.md:32`: a seção 5 punha a proibição de "decisão do time" e o `ERRO-JARVIS:` no Jarvis. O PR os pôs na skill e deixou no núcleo "espera a `DECISÃO DO DONO`" (`R-DECISAO`). Aceito: `agents/jarvis.md:37` manda ler a `kanban-scrum/SKILL.md` antes de disparar ou mover cartão, que é o caminho da falha da seção 3 (recomendado → cartão → brief). O teste prende essa leitura (`test_o_jarvis_espera_o_dono_e_le_o_teste_na_skill`). O brief da etapa autoriza enxugar sem perder as quatro perguntas.
- Os quatro agentes de parecer (`qa-engineer.md:21`, `security-engineer.md:35`, `tech-lead.md:19`, `ux-designer.md:28`) trazem "teste de negócio (`kanban-scrum`) por achado: sim ou dúvida, `(negocio)`, sem cartão". "Ao dono" consta em três; no de segurança, a frase anterior diz "do usuário, pelo Jarvis". Fica mais fraco que a seção 5 num ponto só, o registro da resposta: ver A1.

**Cortes compensatórios (lidos um a um, `git diff --word-diff`).**
- `agents/tech-lead.md` (atenção redobrada, porque o autor é do mesmo papel): na descrição, "com o QA e a segurança" saiu, mas o corpo o mantém (linha 14). "pull request" virou "PR". "com ele" sobrava, porque o título já diz "em dupla com o `software-architect`". "projeto com clareza" virou "projeto"; a missão perde um adjetivo, sem efeito em regra. No achado, `(R-DECISAO)` saiu da linha 19, mas a regra segue citada em "Limites" e no review de ADR. Nada que muda o comportamento do papel.
- `agents/qa-engineer.md`: os quatro campos `bugs_*` viraram `bugs_<criticos|altos|medios|baixos>`. O frontmatter segue validado pelo `forge-check docs` e o modelo `templates/projeto/docs/qa/_modelo.md` lista os campos. O resto troca palavras por equivalentes.
- `agents/security-engineer.md`: a descrição perdeu `docs/security/`, que o corpo mantém (o hook `conformidade` e a pasta). "Texto completo em" virou "Em".
- `agents/ux-designer.md`: troca de palavras equivalente; "para o time" substitui a lista de papéis.
- `skills/kanban-scrum/SKILL.md`, seção 6, o item 4 que saiu: o fechamento do pai só com bloqueantes, críticos e altos fechados segue na linha 87. A nova rodada de review e QA da correção é `R-REVIEW` e `autor-ate-o-merge.md`. Era repetição.

**`skills/kanban-scrum/movimento.md` (fora da lista).** As duas frases saíram da `SKILL.md` sem mudança de texto (coluna fora do quadro, rc 1 e nada gravado; custo do trecho, `lacuna`, nunca 0). A `SKILL.md` aponta para o `movimento.md` duas vezes na mesma linha. É mudança de lugar, sem mudança de regra. Os testes desse comportamento (`tests/test_sobreposicao_quadro.py`) exercitam o `forge-check movimento`, não o texto, e estão verdes no CI. A diretriz 25 (detalhe fora do núcleo) a justifica, e o PR a declara.

**Teste e ferramentas.**
- `tests/test_teste_de_negocio.py`: 3 testes, verdes na cópia (`python3 -m unittest test_teste_de_negocio` em `tests/`: `Ran 3 tests ... OK`). Cada um afirma um mínimo de itens (4 perguntas, 4 agentes), e `linha()` exige uma linha só, o que evita a falsa presença em outro trecho. O autor declara 7 falhas na base 3274417.
- Não há guarda de código no diff (0 linhas em `bin/` e `hooks/`), então não há mutante a declarar. `mutação (specs do diff)` passou no CI.
- Critério de reversão e medida estão no PR (`erros_jarvis`, revisão em 31/12). A linha DECISAO-NEGOCIO-1 em `docs/kanban/melhorias.md` fica com o Jarvis no merge (Histórico de 16/12 04:30).
- Commit único em Conventional Commits, em português, com atribuição. O fragmento `changelog.d/v049-decisao-negocio-p1.md` está presente.

- ci: 4047cc50992b4c774d8a525860e8b546b2ecadd6 verde
`gh pr checks 1560`: todos os checks concluídos passaram, exceto `bateria (espera parecer)` (pendente, à espera do parecer). Suíte 10/10, instalação e mutação verdes.
