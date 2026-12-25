---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mapa-cobre-no-teste
commit: abbcba5029c82ce5f0a34e2bca11694a72e2f6c1
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, o módulo de teste declara em `COBRE` o que cobre, 2.ª rodada (E900.117, PR 1746)

## Achados

- A1 (bloqueante) tests/test_mapa_calculado.py:193 · o teste novo roda `git init` com ambiente montado à mão; `test_ambiente_git.LeituraEstatica` reprova e a parte 6/10 da suíte do CI ficou vermelha (reproduzido aqui). Montar com `sem_git_herdado`, importado de `ambiente_git`.
- A2 (recomendado) bin/forge-testes:1805 · o segundo plano é montado mesmo sem nenhum `COBRE` no repositório, quando é igual ao primeiro: de 0,4 a 2,7 s de CPU a mais por plano cortado (medido). Montar só se algum módulo declara; senão, usar o `detalhe`.
- A3 (recomendado) bin/forge-testes:23 · o `--help` do `--afetados` ainda diz que acima do limite roda só a catraca, o custo e os testes do arquivo; falta o caso novo, em que só o `COBRE` passa do limite e o plano sem ele fica inteiro.

## Parecer
Reprovado, por um bloqueante só, no teste. O código de `bin/forge-testes` está aprovado no mérito: nada nele precisa mudar para a entrega passar.

afrouxamento real: não. Nenhuma regra, teste ou guarda sai. O ajuste do corte só mantém no plano local módulos que antes sairiam, e a conferência do `COBRE` passa a rodar no envio local do diff de teste. Comparei o plano `--afetados` da base, do primeiro head e deste em três casos acima do limite: iguais.

Li só o delta desde `0e7c9eb29`.

**O bloqueante (A1).** A regra do repositório é um ponto único para o ambiente de todo teste que roda git. A falha é determinística, nasceu neste delta e não é da infraestrutura: rerodar o CI não resolve. Conferi a correção em memória: com o import e `ambiente = sem_git_herdado({...}, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)`, a leitura estática não acusa mais nada no módulo. Os outros testes do delta passam.

**1. A correção do corte é a mais simples, e está no lugar certo?** Sim. A decisão fica onde o limite já era decidido, e `corte_local` recebe por `extra` o que tem de ficar, sem caminho novo. São duas partes, as duas necessárias: o plano sem o `COBRE` protege quem já rodava, e a soma de quem declara à parte `regra` atende o A2 da rodada anterior.

**2. O custo do plano montado duas vezes é aceitável?** Sim, e não bloqueia. Medi duas rodadas por caso, alternadas, com a máquina carregada; CPU do primeiro head para este:
- `bin/forge-check`: de 3,2 para 5,0 s e de 3,4 para 6,1 s.
- `bin/forge-testes` com dois testes: de 2,1 para 3,4 s e de 2,8 para 3,4 s.
- `bin/forge-novo`: de 0,6 para 1,0 s, nas duas.

São poucos segundos antes de uma rodada de até mil testes, e só acima do limite. Hoje, porém, é gasto sem ganho, porque nenhum módulo declara `COBRE` (A2).

**3. A leitura repetida de `tests/` ficou de fora: concordo?** Sim. É custo, não defeito, e o autor a declarou no PR. O delta a aumenta, já que o plano cortado lê a pasta mais vezes; o A2 tira a parte maior. O resto pode ir num cartão.

**4. Os sete mutantes novos caem pela guarda que dizem provar?** Sim, os sete de `tests/mutantes/v052-mapa-cobre-no-teste-4.json`, pela leitura. Os três valores do teste do malformado separam o corte antigo, o limite exato e o plano que já passava; ignorar o plano sem declarações derruba os dois primeiros. Tirar a soma de quem declara perde o módulo que cabia, e tirar a conferência da lista de varreduras cai no teste do corte. O job de mutação dessa spec e os das outras quatro passaram no CI.

**5. O corpo do PR e o fragmento dizem o que o código faz?** Sim. Conferi as 71 linhas novas e 13 a menos, os 29 mutantes em 4 specs e a ausência de `COBRE` no repositório. O fragmento descreve o comportamento certo. Na volta, o corpo pode trocar "Não medi esse custo" pela medida acima.

**Rodada anterior:** o A2 (declarado perdido no corte) e o A3 (texto de uso) foram atendidos; o A1 (leitura repetida) segue como recomendação, no item 3.

**Testes rodados aqui:** `tests.test_mapa_calculado`, `CobreDeclarado` e `VarredurasNoPlano` de `tests.test_testes_tocados`, 22 testes, OK; `test_ambiente_git.LeituraEstatica`, 11 testes, 1 falha (A1).

**CI de `abbcba502`:** rodada terminada, com a parte 6/10 da suíte vermelha pelo A1 e a `bateria` vermelha em consequência; as outras nove partes, a instalação e a mutação verdes. Por isso não há linha de CI verde.
