---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-isencao-qa
commit: 75740393653a62fbf3d10e266d32bbd12777299f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, PR 1978 (E900.887, parecer da E900.899)

## Achados
- A1 (recomendado) docs/hooks.md:12 · "classe T, sem QA" e "quem decide é a classe" valem nos projetos; no Forge, a classe T também exige QA e segurança, por `tres_da_catraca`. Falta a ressalva "no Forge, todo PR fora da promoção exige os três". O texto anterior já omitia isso.

## Parecer
Aprovado, com uma recomendação de texto. A ferramenta deixa de imprimir a isenção de QA, e nenhuma exigência mudou.

afrouxamento real: não. As duas funções removidas só alimentavam a impressão da frase no `pr`. O cálculo dos pareceres exigidos (`exigidos_do_pr`, `classe_da_entrega`, `pareceres_exigidos`, `tres_da_catraca`) e a lista de caminhos de controle não estão no diff. Nenhum teste saiu. O rótulo é pedido porque `bin/forge-check` é arquivo protegido.

### As perguntas do brief
**1. Os dois testes que mantêm o nome exigem o mesmo ou mais?** Mais, no que toca ao QA.
- **`test_regra_unica`:** antes conferia o retorno da função que só servia à frase. Agora confere os pareceres que a classe exige, a regra que decide de fato. Ficaram todos os caminhos de antes, e entrou o `.md` em `hooks/`. O `.md` comum tem de dar exatamente `review`; os de controle, o código e o diff vazio têm de incluir `qa`. Nos casos de controle ele olha só o QA; o review por classe está preso, com a lista exata, em `tests/test_classe_risco.py:110`.
- **`test_md_comum_com_review_e_sem_qa_passa`:** segue exigindo código 0. No lugar da frase, exige a linha da classe T e que a frase não apareça.

**2. Algo ainda chama as funções removidas?** Não. A busca no repositório só as encontra na spec de mutantes deste item, como condição apagada, e numa proposta antiga em `docs/propostas/`. O dublê em `tests/test_pre_envio_brief.py` saiu junto, e as asserções desse teste são as mesmas.

**3. A linha 12 do `docs/hooks.md` diz o que o código faz?** Nos projetos, sim: `.md` comum é classe T e pede só o review; os caminhos listados são classe C e pedem os dois. No próprio Forge falta uma ressalva (A1). Não bloqueia: a omissão já existia, a frase nova não muda comportamento, e a ferramenta imprime os três exigidos.

**4. As guardas têm prova?** Sim. A cobertura da spec não acusa falta, e as três condições apagadas estão declaradas isentas com motivo correto. O teste novo cobre o `.md` em `hooks/` com `--base` e sem, os dois ramos de onde a frase saiu.

### Provas
- `python3 -m unittest -q tests.test_isencoes tests.test_pre_envio_brief`: 46 testes, `OK`.
- `bin/forge-mutante --cobertura` e `--conferir`, com a base do brief: sem falta, e trechos no lugar.
- `forge-check classe` no commit deste PR que só muda `docs/hooks.md`: classe T, com `review, qa, revisao-seguranca` exigidos. É a prova do A1.
- Checks do commit revisado: concluídos e verdes, com a suíte e a mutação do diff. Pendentes só os dois que esperam o parecer e o rótulo; pulados só os do push na develop e a cobertura informativa.

- ci: 75740393653a62fbf3d10e266d32bbd12777299f verde
