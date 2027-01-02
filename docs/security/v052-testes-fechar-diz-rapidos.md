---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-fechar-diz-rapidos
commit: 497c9dbf1c94f7e19c0ecf2bd318f5f0bd6dfce5
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052, test_fechar_diz_o_que_houve mais rápido (PR 2091, E900.1739 e E900.1757)

**Rodada 2 (E900.1757): aprovado.** O bloqueante e a recomendação da rodada 1 estão resolvidos, com prova, e o delta não traz achado novo. Delta lido: `447058dbc..497c9dbf1`, um commit, 3 linhas a mais e 2 a menos em `tests/test_fechar_diz_o_que_houve.py`.

- afrouxamento real: não. O teste da opção interna volta a acusar limpeza antes da recusa, como na base, e o módulo inteiro acusa o mesmo que a base (S3). O `forge-fechar`, os ganchos, a catraca e a configuração dos testes não mudam, e nenhum teste saiu.
- CI no head 497c9dbf1c94f7e19c0ecf2bd318f5f0bd6dfce5: as 10 partes da suíte, a instalação e a catraca verdes. Pendente só `bateria (espera parecer)`.

## Gatilhos
Gatilhos: controles do Forge (testes das travas do forge-fechar)

## Sondas
- S1 · forge-fechar com `git worktree prune` antes da recusa do `--repetida`, em `test_a_opcao_interna_sem_numero_de_pr_para` · espera: teste cai, como na base · obtido: cai 2 vezes no head e na base; no head da rodada 1 passava
- S2 · estado de `bin/git` na entrada de cada rodada, nos 21 testes de três classes do módulo · espera: link só com falha armada · obtido: 20 rodadas sem falha, sem `bin/git`; 4 armadas, link para o git falso da pasta do teste
- S3 · forge-fechar com `git worktree prune` no começo de toda rodada, módulo inteiro, teste da base contra teste do head · espera: os mesmos testes caem · obtido: os mesmos 2 testes, com 5 falhas, nos dois

## Detalhe dos achados
**A1 fechado.** O teste arma `falha_delete` com zero (`tests/test_fechar_diz_o_que_houve.py:284`): o `git` que registra volta a valer e não provoca falha. Sem alteração no programa, o teste passa; com a da S1, cai. A sonda usou o `worktree prune`; `branch -D` e `push --delete` são anotados pelo mesmo `git` falso (`tests/test_fechar.py:246` e `tests/test_fechar.py:266`), lido, não rodado de novo.

**A2 fechado.** O link só nasce com falha armada e aponta para a pasta do teste (`tests/test_fechar_diz_o_que_houve.py:79`). Sem falha armada, `bin/git` não existe, e uma escrita nele cria um arquivo na pasta temporária, sem chegar ao programa da máquina (S2).

**Nenhum outro teste depende das linhas que o git real não registra.** As outras leituras do registro no módulo filtram chamadas do `gh` ou do `forge-check`, e a S3 confirma: a alteração que limpa em toda rodada derruba os mesmos testes na base e no head. O segundo que cai nos dois (`test_so_o_recomeco_filho_da_cadeia_herda_a_trava_da_primeira_rodada`) usa outro ambiente, que não passa pela mudança. O módulo vizinho, `tests/test_fechar_recusa_legivel.py`, só usa deste a classe do parecer corrigido, também fora da mudança.

O texto do PR foi corrigido: diz agora que um teste dependia dessas linhas e que ele arma o `git` que registra.

## Riscos aceitos e ferramentas
Nenhum risco aceito. As sondas rodaram em cópias descartáveis e repositórios temporários. A suíte inteira ficou com o CI. A mutação das três specs do módulo é da etapa de QA; o check de mutação do CI passa vazio neste diff. Varreduras de segredo e de análise estática não rodaram: o delta são três linhas de teste, sem dependência nem workflow.

## Rodada anterior (E900.1739, commit 447058dbc): reprovado
Mantida como registro; vale a rodada 2. Os números de linha e das sondas são os daquela rodada.

Reprovado por um defeito pequeno: um teste deixou de ver as operações destrutivas do `git` e passa verde onde antes caía. A correção é uma linha. O resto da mudança é seguro: o `git` real só agiu na pasta temporária de cada teste.

- CI no head 447058dbcd44cdd40f5818e9e225c0541dfbfd64: a suíte e os demais checks concluídos e verdes; só o agregador da bateria espera os pareceres.
- afrouxamento real: sim, em um teste (A1). O `forge-fechar`, os ganchos, a catraca e a configuração dos testes não mudam, e nenhum teste saiu. Com o A1 corrigido, a resposta passa a ser não.

### Rodada 1: Achados
- A1 (bloqueante) tests/test_fechar_diz_o_que_houve.py:289 · O teste exige registro vazio, mas sem falha armada o git real não registra `branch -D`, `push --delete` nem `worktree`. Um forge-fechar que apaga a branch antes de recusar a opção passa verde; na base, cai. Armar o git falso nesse teste.
- A2 (recomendado) tests/test_fechar_diz_o_que_houve.py:80 · `bin/git` vira link para o git da máquina: um teste futuro que escreva nesse caminho depois de `fechar` grava no programa real, se quem roda puder. Sem falha armada, deixar `bin/git` ausente, e o PATH acha o real.

### Rodada 1: Sondas
- S1 · forge-fechar com `git branch -D melhoria/x` antes da recusa do `--repetida`, em `test_a_opcao_interna_sem_numero_de_pr_para` · espera: teste cai, como na base · obtido: passa no head; na base cai com `git branch -D melhoria/x` no registro

### Rodada 1: Detalhe dos achados
**A1.** Severidade baixa, esforço P, dono: `qa-engineer`. O teste prova que a opção interna sem número de PR para sem fazer nada, e a prova é o registro vazio. O registro juntava as chamadas do `gh`, do `forge-check` e as operações destrutivas do `git`; agora, sem falha armada, só junta as duas primeiras. Não há ataque: o risco é uma regressão futura que apague uma branch sem o teste acusar. Bloqueia porque a entrega pede que nenhum teste de controle fique verde por deixar de conferir essas operações, e a perda está provada (S1).

Correção mínima: `self.marca("falha_delete", "0")` no começo do teste. O nome arma o `git` falso, e o zero não provoca falha. Numa cópia descartável, com ela o teste passa no programa normal e cai no da S1. O texto do PR também precisa de ajuste: diz que nenhum teste confere essas linhas por nome, mas este confere a ausência de todas.

Li as outras asserções do módulo sobre o registro: todas filtram chamadas do `gh` ou do `forge-check`, que continuam registradas. Este é o único teste atingido. O outro módulo que importa este (`tests/test_fechar_recusa_legivel.py`) só usa a classe do parecer corrigido, que não passa pela mudança.

**A2.** Severidade informativa, esforço P, dono: `qa-engineer`. Nenhum teste de hoje escreve em `bin/git` depois de `fechar` nesse ambiente, então nada é atingido. O hábito existe ao lado: `tests/test_fechar_2b_head_rotulo.py:108` reescreve esse arquivo. Com um programa de mentira no lugar do real, a escrita passou pelo link e trocou o alvo. Correção: criar o link só quando há arquivo armado. Numa cópia descartável, com A1 e A2 corrigidos, os 11 testes de `PrDaPrimeiraRodada` e `EnsaioELogDo2b` passam.

**O git real fica na pasta descartável.** Rodei os 46 testes do módulo no head com um `git` que anota pasta, argumentos e ambiente e chama o real: 46 verdes, 3676 chamadas.
- Pasta: nenhuma chamada fora da pasta temporária do teste ou do modelo de repositório. Isso inclui as 13 `branch -D`, as 14 `push --delete` e as 18 `reset --hard`.
- Rede: nenhum endereço de rede nos argumentos. O `origin` é uma pasta local, e o `gh` continua falso.
- Configuração da pessoa: não é lida. A pasta pessoal das rodadas é a temporária. As chamadas que preparam o modelo herdam a pasta pessoal, mas com a configuração global apontada para o vazio e a do sistema desligada. Algumas chamadas das ferramentas auxiliares limpam essas variáveis e podem ler a configuração do sistema, não a da pessoa; isso não vem deste PR.

Os falsos já repassavam ao mesmo `git` real, com o mesmo ambiente, o que não estava armado para falhar; a mudança só tira o intermediário.

**O que arma o falso.** A lista sai do texto dos dois falsos e traz os 20 nomes que eles leem. O prefixo `falha_` também arma com falhas que são só do `gh`, o que erra para o lado seguro. A decisão é tomada na entrada de `fechar`: um arquivo criado no meio da rodada não armaria o falso. Nenhum teste do módulo cria no meio um arquivo que o `git` falso leia; o `falha_estado`, criado assim em um teste, é só do `gh`.

### Rodada 1: Riscos aceitos e ferramentas
Nenhum risco aceito. A suíte inteira ficou com o CI. A mutação das três specs do módulo não rodou aqui: é da etapa de QA, e o check de mutação do CI passa vazio neste diff.
