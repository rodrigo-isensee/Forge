---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-p1
commit: 04a852c3c64e45e2cc669c1675246e2efa32922e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049 (DECISAO-NEGOCIO-1, PR 1560, revalidação E1.2518)

Revalidação por delta (H3). Revisor distinto do autor. Cópia de leitura própria por `forge-copia clone` (tech-lead-3), no head 04a852c3. Delta lido: `forge-check parecer delta docs/reviews/v049-decisao-negocio-p1.md`, de 4047cc50 a 04a852c3. No domínio entraram `agents/security-engineer.md`, `skills/kanban-scrum/SKILL.md`, `skills/kanban-scrum/movimento.md` e `tests/test_teste_de_negocio.py`, todos do commit 04a852c3 (E1.2517). Os commits 4047cc50..956b5a98 tocam só pareceres. A rodada anterior fica no git.

## Achados
- A1 (recomendado) templates/projeto/docs/reviews/_modelo.md:1 · Da rodada anterior, segue aberto: os modelos de parecer não têm onde gravar a resposta "não" do teste de negócio. Fora do delta. Cartão depois do merge.
- A2 (recomendado) skills/kanban-scrum/SKILL.md:78 · A ressalva entrou entre "Sim ou dúvida: `(negocio)`" e "O Jarvis o leva ao dono", e o "o" passa a poder apontar para o achado de segurança. Sugestão: "O Jarvis leva o `(negocio)` ao dono" ou a ressalva no fim do item.

## Parecer
Aprovado. O delta fecha o A1 de segurança (E1.2510) com a correção mínima que ele pedia, só em texto, e com um teste que cai sem ela.

**Ressalva de segurança.**
- `skills/kanban-scrum/SKILL.md:78`: o achado de segurança com caminho de ataque segue `R-SEGURANCA` (bloqueante ou aceite em `docs/security/aceites/`) e não vira `(negocio)`. As quatro perguntas, "sim ou dúvida", "sem cartão nem brief" e a exigência da `DECISÃO DO DONO` seguem intactas. A ordem das frases deixa um pronome ambíguo (A2), sem mudar a regra.
- `agents/security-engineer.md:35`: a mesma ressalva, na linha do teste de negócio. Ela está coerente com `R-SEGURANCA` (privacidade sem ataque é `(negocio)`) e com o aceite formal de risco.

**Cortes compensatórios (lidos um a um).**
- `agents/security-engineer.md`, descrição: "de forma defensiva e estática" virou "defensivo e estático". É a mesma coisa.
- `agents/security-engineer.md:8`: saiu "Você propõe; o dono do artefato implementa." O mesmo conteúdo segue em `Limites`, "Não altera código de produção nem workflow: propõe".
- `agents/security-engineer.md:21`: saiu "Seu parecer é sobre o commit final." Isso continua coberto na linha 15, onde o `commit` do frontmatter é o Revisar-sha.
- `skills/kanban-scrum/SKILL.md:67`: as duas referências ao `movimento.md` viraram uma só, sem perder o que ela aponta.
- `skills/kanban-scrum/SKILL.md:86`, a frase movida: os registros do histórico no retrabalho (`Code review -> Em andamento` no pai, `Entrada -> Em andamento` nos bugs) foram para `skills/kanban-scrum/movimento.md:6` com o texto igual. O `movimento.md` é o detalhe do `forge-check movimento`, que grava essas linhas, e a `SKILL.md` aponta para ele na seção "Histórico". No item ficou a métrica (cartão devolvido). O texto não aparece em nenhum outro lugar fora dos pedidos, então nenhuma referência quebrou. É só mudança de lugar.

**Teste novo.**
- `tests/test_teste_de_negocio.py:52`, `test_achado_de_seguranca_com_ataque_nao_vira_negocio`: a ressalva tem que estar na linha única do teste de negócio na skill e na linha do agente. Como `linha()` exige uma só ocorrência, presença falsa em outro trecho não passa. Na cópia, `python3 -m unittest discover -s tests -p test_teste_de_negocio.py` deu `Ran 4 tests ... OK`.
- Sonda de falha: com a `SKILL.md` de 956b5a98 e o resto no head, a saída foi `FAILED (failures=1)`. Com o `agents/security-engineer.md` de 956b5a98, também `FAILED (failures=1)`. As duas metades do teste prendem o texto. Restaurei os arquivos, e a árvore ficou limpa.
- O delta não tem guarda de código (0 linhas em `bin/` e `hooks/`), então não há mutante a declarar. `mutação (specs do diff)` passou no CI.
- Commit único em Conventional Commits, em português, que cita a etapa.

- ci: 04a852c3c64e45e2cc669c1675246e2efa32922e verde
`gh pr checks 1560` no head 04a852c3: todos os checks concluídos passaram, inclusive a suíte 10/10, a instalação, a mutação, `bateria (pareceres)` e `catraca`. Fica pendente só `bateria (espera parecer)`, que espera este parecer.
