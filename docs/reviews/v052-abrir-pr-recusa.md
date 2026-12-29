---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-recusa
commit: 9156190062889b19edc192842ccc6fe6242703e3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, PR 1967 (E900.830, parecer da E900.837)

## Parecer
Aprovado, sem achados. A recusa por teste que saiu ou mudou de nome passa a dizer o que fazer, e a lista de arquivos fora do UTF-8 passa a dizer quantos ficaram de fora. Só o texto muda.

afrouxamento real: não. As condições que decidem a recusa, a lista de nomes sempre aceitos e os códigos de saída são os mesmos da develop. Nenhum teste nem mutante saiu.

### As perguntas do brief
**1. Só o texto muda?** Sim. Em `bin/forge-abrir-pr`, o filtro que decide a falta `brief:` não está no diff; o `if` novo fica dentro da função que escreve o fim da mensagem. Na falta da catraca, a função devolve uma falta nos mesmos casos, com ou sem o "(e mais N)". Uma sonda chamou `fora_do_brief` da base e do head com 18 nomes, dois briefs, com e sem a raiz: as faltas são as mesmas, na mesma ordem, e só diferem pelo texto novo.

**2. O texto novo acusa o caso certo?** Sim. Dos nomes sempre aceitos, só o `tests/test_*.py` ausente do HEAD chega a ser falta: o presente é aceito pelo `realinhado_do_declarado` do `forge-check`, e parecer e spec do pedido nunca caem no filtro. O oráculo do portão mantém o remédio próprio, e arquivo comum ou em pasta com nome de teste continua sem remédio.

**3. As duas mensagens esperadas ficaram mais frouxas?** Não. Em `tests/test_forge_abrir_pr.py`, as duas seguem comparando a lista inteira por igualdade, no mesmo cenário. O caso do teste apagado ainda confere a saída 1 e que o `gh` não foi chamado; o dos sete arquivos agora exige também o "(e mais 2)".

**4. O remédio dá para cumprir, sem contornar a trava?** Sim. Devolver o teste o põe de novo no HEAD, onde é aceito. O brief selado que declara o nome também é aceito, como já prova `test_teste_removido_declarado_no_brief_passa`. O selo do brief continua exigido, e a catraca ainda acusa o teste apagado e espera o rótulo do dono.

**5. O limite conhecido está dito?** Sim. O PR diz, em "O que não foi verificado", que o teste removido com caractere oculto no nome continua com a mensagem antiga, que manda renomear. Ele segue recusado, como antes.

### Provas
- `python3 -m unittest -q tests.test_abrir_pr_recusa` na cópia de revisão: 6 testes, `OK`.
- A suíte e a mutação não foram rodadas aqui: valem as do CI do commit revisado, com a spec do item verde.
- A docstring, o changelog e o corpo do PR batem com o diff. O item tem 12 linhas mexidas no script, dentro do teto.
- Checks do commit revisado: concluídos e verdes, fora o status que espera o parecer. Os pulados são os jobs só do push na develop e a cobertura informativa.

- ci: 9156190062889b19edc192842ccc6fe6242703e3 verde
