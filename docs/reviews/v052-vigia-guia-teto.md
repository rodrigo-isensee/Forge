---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-guia-teto
commit: 93953f7d0989121c43267736add3e0e240617552
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, PR 1769 (E900.217, parecer da E900.238)

## Achados
- A1 (recomendado) skills/esperar-estado/envio-longo.md:49 · Com `mergeable` CONFLICTING o vigia já sai `fim=conflito`; nesta saída a última leitura não era conflito, e a primeira conferência sugerida quase sempre dá negativo. Sugestão: pôr antes a do workflow.
- A2 (recomendado) skills/esperar-estado/SKILL.md:16 · A regra 6 manda lançar o "laço sem teto"; com o título novo, só a seção "à mão" do guia tem esse nome, e ela é a reserva. Sugestão: a regra 6 citar o `forge-vigiar-ci` pelo nome.

## Parecer
Aprovado, com dois recomendados. O guia passa a dizer o que o `forge-vigiar-ci` faz hoje no PR aberto sem check nenhum, e o teste prende a frase ao script.

afrouxamento real: não. Comparado com a develop, mudam só o texto do guia, um teste, uma lista de mutantes e o fragmento. Nenhum script, limite, teste ou trava existente mudou.

### As perguntas do brief
**1. O texto confere com o script?** Sim, lido contra `bin/forge-vigiar-ci`:
- **Parada na 20.ª leitura seguida, código 2:** `TETO_SEM_CHECK` (linha 67) e a saída das linhas 280 a 283.
- **O status de espera não conta:** a linha 281 só zera a conta com um nome fora de `SINAIS`.
- **Com um check do CI, sem teto:** a conta zera a cada leitura. O outro limite, o do `mergeable` com o CI verde, segue dito no parágrafo seguinte do guia.
- **Próximo passo:** os dois comandos servem, mas a ordem pode melhorar (A1).

**2. Está curto e simples?** Sim. São quatro linhas, com a mensagem literal, o código e o que fazer. Separar o parágrafo dos exigidos ajuda a leitura.

**3. O teste lê o número do script, sem copiar?** Sim. Ele roda o `main` do script com o PR sem check, usa a frase e o código que saíram e confere o número por `TETO_SEM_CHECK`. Se o script mudar o número ou a frase, o teste cai até o guia acompanhar.

**4. Os mutantes morrem pelo motivo certo?** Sim, pela leitura: o guia sem a frase e o guia com 21 leituras caem na mesma asserção, a que procura no guia a frase impressa pelo script. O check de mutação do CI está verde no commit revisado.

**5. O corpo do PR confere com o diff?** Sim. Arquivos, medida e reversão batem. O corpo declara que os mutantes não rodaram na máquina do autor e que a regra 6 da `SKILL.md` ficou fora (A2).

### Provas
- `python3 -m unittest tests.test_vigia_guia` na cópia de revisão: 2 testes, `OK`.
- `forge-testes --vermelho origin/develop --modulos test_vigia_guia`: os 2 testes passam no head e falham por asserção com o guia da base 4343ad22face.
- `forge-mutante` local: recusado por CPU estrangulada no cgroup, nada executado; vale o check de mutação do CI.
- Checks do commit revisado: todos concluídos e verdes, fora o status que espera o parecer. Os pulados são os jobs só do push na develop e a cobertura informativa.

- ci: 93953f7d0989121c43267736add3e0e240617552 verde
