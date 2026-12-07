---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissa-caixa
commit: ae5dba1027447dacaac67e324babf4b76938a042
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.835, PR 1295, pergunta aberta casa a etapa sem caixa e só avisa no rótulo)

## Escopo lido
Diff `399f3d81..ae5dba10`, 1 commit: `bin/forge-check` (`premissa_da_pergunta_aberta`, 7 linhas: `re.I` na casa da etapa e a exigência do rótulo no `so_avisa`), `tests/test_selo_e_entrega.py` (2 testes em `SelarPerguntaAberta`), `tests/mutantes/v049-selar-premissa-aberta.json` (2 mutantes novos, 2 ajustados ao texto novo) e `changelog.d/v049-selar-premissa-caixa.md`.

## Conferência
- Requisito (E1.832, furos A1 e A3 do parecer de segurança do PR 1293): faz o que foi pedido, sem mais. A2 do review e A2 da segurança ficam fora, declarados no PR.
- A1, etapa sem caixa (`bin/forge-check:10416`): o `re.I` só muda a caixa; as bordas da casa (`(?<![\w.])` e `(?!\w|\.\d)`) não mudam, então a subetapa e o prefixo seguem sem casar errado (o mutante da subetapa morreu no texto novo).
- A3, o rótulo (`bin/forge-check:10421`): no texto, `r[óo]tulo` sem caixa. Sondei 5 literais com `Cobre: E1.1`, pela classe de teste do diff. "APLICA O RÓTULO?" e "aplica o rotulo?" só avisam (rc=0), certo. "aplica o afrouxa-regra?", sem a palavra rótulo, reprova (rc=1). A guarda é mais estreita que a correção pedida pela segurança, que aceitava `rótulo` ou `afrouxa-regra` (A2). Escapa a pergunta de negócio marcada `afrouxa-regra` em que a palavra aparece por acaso. "o rótulo do campo pode ficar opcional?" só avisa (rc=0). "libera a guarda antes do trabalho e o rótulo vem depois?" também (A1).
- Leitura do julgamento pedido no brief: o tipo vem de quem pergunta, e qualquer leitura do texto pode ser contornada por quem escolhe as palavras. A guarda nova fecha o caso do A3 da segurança (a pergunta sem nada de rótulo) e não recusa nenhuma pergunta real do rótulo no v049. A de 07/12 08:59 e a de 07/12 10:54 citam a palavra. As de 05/12 19:11, 05/12 19:53 e 07/12 09:16 (confirmação de trecho, exceção e guarda liberada antes do trabalho) não citam e passariam a reprovar, que é o efeito pedido. Os dois furos restantes exigem duas falhas juntas: o tipo errado e a palavra no sentido de etiqueta de tela, comum nos projetos. Por isso são recomendados, sem gatilho.
- Testes: os 2 novos são de comportamento (rc e texto exato da premissa), pelo `brief selar` real. Rodei `python3 -m unittest tests.test_selo_e_entrega.SelarPerguntaAberta`: 5 testes, OK.
- Mutantes declarados (`tests/mutantes/v049-selar-premissa-aberta.json`): há um por linha de guarda mudada (10416 e 10421). Rodei `bin/forge-mutante tests/mutantes/v049-selar-premissa-aberta.json --processos 1` no head: 9 mutantes, 9 morreram.
- Tamanho (H1): 7 linhas de código, um comportamento. Commit em Conventional Commits, com o fragmento de changelog e sem tocar no `CHANGELOG.md` nem na versão.
- Rótulo: a catraca diz "sem afrouxamento real"; o rótulo não é deste parecer.
- ci: ae5dba1027447dacaac67e324babf4b76938a042 verde

## Achados
- A1 (recomendado) bin/forge-check:10421 · `r[óo]tulo` solto aceita a palavra em qualquer sentido: a pergunta de negócio marcada afrouxa-regra que cite o rótulo de um campo, ou que diga "o rótulo vem depois", só avisa (sondado, rc=0). Cartão: exigir o rótulo junto de `afrouxa-regra` ou de `--add-label`.
- A2 (recomendado) bin/forge-check:10421 · a pergunta legítima "aplica o afrouxa-regra?" sem a palavra rótulo reprova (sondado, rc=1); a correção da segurança aceitava `afrouxa-regra` no corpo. Cartão: procurar também `afrouxa-regra` depois do cabeçalho do tipo.

## Parecer
Aprovado no head ae5dba10. A1 e A3 da segurança do PR 1293 estão fechados, com teste de comportamento e um mutante por guarda mudada, todos mortos. O CI do head está verde, fora `bateria`, `catraca` e `bateria (pareceres)`, que esperam o parecer ou o rótulo. Os dois recomendados afinam a leitura de "fala do rótulo" e viram cartão nas ideias depois do merge. A solução de fundo é um tipo próprio para a pergunta do rótulo no `forge-dono`, em vez de ler o texto.
