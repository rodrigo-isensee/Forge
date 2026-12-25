---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mapa-cobre-no-teste
commit: abbcba5029c82ce5f0a34e2bca11694a72e2f6c1
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, o módulo de teste declara em `COBRE` o que cobre (E900.116, PR 1746)

## Gatilhos
Gatilhos: controles do Forge (`bin/forge-testes`, que escolhe os testes do envio local).

## Achados

- A3 (bloqueante) tests/test_mapa_calculado.py:193 · a suíte do CI está vermelha (parte 6/10; reproduzido aqui): o teste novo roda git num repositório temporário com `ambiente` que não passa por `sem_manutencao`, e a leitura estática reprova. Montar o ambiente com `sem_manutencao`, de `tests/ambiente_git.py`.

## Sondas

- S1 · test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico · espera: OK, sem problema em test_mapa_calculado.py · obtido: falha, "test_mapa_calculado.py:193: `ambiente` não é montado com sem_manutencao"

## Parecer
Reprovado só pelo A3, no teste. O código de `bin/forge-testes` está correto e não tem achado de segurança.

afrouxamento real: não. Nenhuma regra, teste ou guarda sai, e o CI do PR segue rodando a suíte inteira.

**Delta lido:** `git diff 0e7c9eb29 abbcba502 -- bin tests`.

**Achados anteriores:**
- **A1, resolvido** (`bin/forge-testes:1806`): se o plano sem as declarações cabe no limite, ele fica inteiro e só sai quem não coube.
- **A2, resolvido pelo comentário** (`bin/forge-testes:544`): o texto agora diz que a declaração troca a suíte completa pelo plano dirigido. O desenho ficou, e a conferência `MapaCobreOQueOsTestesLeem` acusa no CI o leitor que ficar de fora.

**1. O `COBRE` malformado de outro módulo ainda tira algo que a base rodava?** Não. Comparei base e head na mesma árvore, em 150 repositórios de brinquedo sorteados: nenhum módulo perdido. Em 15 deles o corte novo agiu.

**2. O corte novo erra para o lado de rodar mais?** Sim.
- **Plano sem as declarações dentro do limite:** fica inteiro, e quem entrou por `COBRE` só soma se couber.
- **Plano já acima do limite sem elas:** vale o corte de sempre, com os declarados depois da regra do mapa, sem lhe tirar vaga.
- **Limite exato:** com 1.000 testes o plano fica inteiro; com 1.001 é cortado. Confere com o teste novo e com a sonda.

**3. O `COBRE` bem formado que passa do limite é pior que uma linha nova do mapa?** Não, é igual. Ele ainda pode levar ao corte e tirar quem só cita o caminho, porque o texto da declaração também conta como citação. Com módulos de 499, 500, 999 e 1.000 testes, a declaração e a linha do mapa deram o mesmo plano. A simples citação, que já existe na base, corta mais. O aviso lista os módulos cortados.

**4. O comentário diz o que o código faz?** Sim, no cabeçalho, na `regra_do_cobre` e no `corte_local`.

**Mutação no CI, neste head:** as 5 specs do diff passaram, inclusive `tests/mutantes/v052-mapa-cobre-no-teste-4.json`, a do corte novo, que o autor não rodou.

**Testes rodados aqui:** `tests.test_mapa_calculado`, `CobreDeclarado` e `LeituraEstatica`: 30 testes, 1 falha, a do A3. No CI, as outras 9 partes da suíte passaram.

**Para a volta:** corrigido o A3 só no teste e com o CI verde, não há mais nada a rever em `bin/forge-testes`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código e sondas locais em pasta de brinquedo; nenhuma varredura externa.
