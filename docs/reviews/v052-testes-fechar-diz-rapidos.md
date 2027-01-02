---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-fechar-diz-rapidos
commit: 497c9dbf1c94f7e19c0ecf2bd318f5f0bd6dfce5
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052, test_fechar_diz_o_que_houve mais rápido (PR 2091, E900.1737 e E900.1756)

- ci: 497c9dbf1c94f7e19c0ecf2bd318f5f0bd6dfce5 verde

## Sondas
- S1 · 447058db, `git worktree prune` antes da recusa do `--repetida`, em test_a_opcao_interna_sem_numero_de_pr_para · espera: o teste cai, como na base (2 falhas) · obtido: 0 falhas
- S2 · 497c9dbf, a mesma alteração, no mesmo teste · espera: o teste cai (2 falhas) · obtido: 2 falhas, com `git worktree prune` no registro; sem a alteração, o teste passa

## Rodada 2 (E900.1756): aprovado
Revisor: outra instância do mesmo papel, que não escreveu o código nem o parecer da rodada 1. Delta lido: `447058dbcd44cdd40f5818e9e225c0541dfbfd64..497c9dbf1c94f7e19c0ecf2bd318f5f0bd6dfce5`, um commit, só em `tests/test_fechar_diz_o_que_houve.py` (3 linhas entram, 2 saem). Nenhum achado novo.

afrouxamento real: não. O único teste que tinha deixado de conferir algo voltou a conferir, e o delta não tira nem troca asserção.

- **A1 (era bloqueante): resolvido.** O teste agora arma `falha_delete` com `0`: o git que registra volta, e não falha, porque a falha só vem com número maior que zero. A S2 prova que o teste voltou a cair.
- **A2 (era recomendado): resolvido.** `bin/git` só nasce com arquivo que arme o falso. Medido em todas as rodadas do módulo que passam pelo `fechar` mudado: nas 36 sem arquivo armado, `bin/git` não existe e o PATH acha o git real; nas 7 armadas, o link aponta para o falso da pasta temporária.
- **Outro teste que dependa da ausência dessas linhas:** nenhum. Li as asserções do módulo inteiro: só o teste do A1 exige o registro vazio. As outras de ausência olham chamadas do `gh`, a mensagem, o estado do servidor ou a trava.
- **Texto do PR:** corrigido; diz que um teste dependia das linhas e o que mudou nele.

Com a medição ligada, o módulo passou inteiro: 46 testes, 0 falhas. A suíte completa é a do CI, verde neste head. A mutação das três specs do módulo é do QA e não entra neste parecer.

## Rodada 1 (E900.1737): reprovado, no head 447058dbcd44cdd40f5818e9e225c0541dfbfd64
Lido: o diff inteiro contra a `develop` (`2d0bb7b17a2ac7cd88b2e9ab47e59b11853c6637`), o módulo inteiro, os ambientes que ele herda, os dois `git` falsos e o módulo que o importa.

Achados daquela rodada, com o texto original; as linhas são as daquele head:
- A1 (bloqueante) tests/test_fechar_diz_o_que_houve.py:289 · O teste exige registro vazio, mas sem falha armada o git real não registra `worktree`, `branch -D` nem `push --delete`: um forge-fechar que os rode antes da recusa passa verde, e na base cai. Armar o git falso neste teste
- A2 (recomendado) tests/test_fechar_diz_o_que_houve.py:80 · `bin/git` vira link para o git da máquina: um teste futuro que escreva nesse caminho depois de `fechar` grava no programa real, se quem roda puder. Criar o link só com falha armada; sem ele, o PATH já acha o real

**Reprovado por um teste que deixou de conferir o que conferia.** A correção é pequena, e o resto da mudança está certo.

afrouxamento real naquele head: sim, em um teste (A1). Os outros 45 conferem o mesmo que antes. Com o A1 corrigido, a resposta passa a ser não.

**A1.** O teste prova que a opção interna sem número de PR para sem fazer nada, e a prova é o registro vazio. Sugestão: `self.marca("falha_delete", "0")` no começo do teste, que arma o `git` falso sem provocar falha; não a executei. O texto do PR também precisa de ajuste: ele diz que nenhum teste confere essas linhas por nome, mas este confere a ausência de todas.

**A2.** Nenhum teste de hoje é atingido. O hábito existe ao lado: `tests/test_fechar_2b_head_rotulo.py` reescreve `bin/git` antes da rodada. Com um alvo de mentira no lugar do git real, a escrita atravessou o link e trocou o alvo.

A segurança chegou aos mesmos dois pontos. Eu já os tinha separado na leitura, e li o parecer dela antes de rodar a S1, que usa outro mutante.

### O que foi conferido na rodada 1
- **Dependência do git falso:** nenhuma nas rodadas sem falha armada. Dos 46 testes, 39 passam pelo `fechar` mudado, em 43 rodadas: 38 com o git real e 5 com o falso. Comparei cada rodada com e sem a mudança, pelo trace do próprio git: mesmos comandos na mesma ordem, mesmo código de saída e mesmas chamadas do `gh` e do `forge-check`.
- **Arquivo criado no meio da rodada:** só um teste cria um nome que arma o falso (`falha_estado`), e quem o lê é o `gh` falso. Nada se perde.
- **Lista de arquivos que armam:** traz os nomes que os dois falsos leem. Esvaziada, os 3 testes com falha real do git caem.
- **Linhas que saíram do registro:** `branch -D` e `push --delete` somem em 12 testes. Nenhum deles as confere; as outras asserções sobre o registro filtram o `gh` ou o `forge-check`. `tests/test_fechar_recusa_legivel.py` só usa partes de `ParecerCorrigido`, que não passa pelo `fechar` mudado.
- **Alcance do git real:** as rodadas só abriram o repositório da pasta temporária, e o `origin` é uma pasta ao lado dele, sem rede. A configuração global é a do teste, e a do sistema está desligada. O falso já repassava ao mesmo git com o mesmo ambiente.

Na comparação, um teste passou dos 60 s de prazo, no modo antigo e com a máquina carregada. Repetido sozinho, passou em 63 s no total, com o mesmo resultado do modo novo.

CI daquele head: a suíte e os demais checks estavam verdes; o vermelho era o status do parecer da segurança, e os pendentes esperavam os pareceres.
