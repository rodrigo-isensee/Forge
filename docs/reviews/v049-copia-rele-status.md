---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-rele-status
commit: c88b351c464fb3451eaf14c8ec389027dccb3992
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049, a cópia é relida depois da última consulta (PR 1833, E1.4105)

## Achados
- A1 (bloqueante) bin/forge-copia:1189 · com o índice de commits danificado longe do HEAD e o PR mesclado, a cópia que a develop segura passa a sair no limpar e no varrer: se a 1.ª leitura acusa commit, o erro da leitura com o índice nunca é visto. Reproduzido; o PR diz que só segura mais e não tem rótulo
- A2 (recomendado) bin/forge-copia:1589 · a tabela do PR diz que o `log -g` dá o mesmo rc e a mesma saída sem o índice; com dano na entrada do próprio HEAD, o rc passa de 128 a 0. O status ainda segura a cópia: basta corrigir a tabela

## Sondas
- S1 · worktree, PR mesclado, 41 commits na branch, índice danificado a 20 do HEAD, `limpar` · espera: fica, como na develop · obtido: apagada
- S2 · a mesma worktree, `varrer --apagar` · espera: fica, como na develop · obtido: apagada
- S3 · clone criado de branch já existente no remoto, mesmo dano, `limpar` e `varrer --apagar` · espera: fica, como na develop · obtido: apagada nos dois

## Parecer
Reprovado por um bloqueante, com correção pequena. O objetivo principal, reler a cópia depois da última consulta, está certo. Quem revisou não escreveu o código.

- ci: c88b351c464fb3451eaf14c8ec389027dccb3992 verde

**A1, o que acontece.** O `ler_nos_dois` só faz a leitura com o índice quando a leitura sem ele nada acusa. Na cópia com PR mesclado, a primeira lista de commits sempre acusa, e o erro do índice, que na develop encerrava a conferência ali, não aparece. A lista seguinte já desconta o PR, percorre menos histórico e pode não chegar ao ponto danificado. Na sonda da worktree, com dano em vários pontos, a cópia ficou nos dois programas até 15 commits do HEAD e passou a sair a partir de 16.

**Alcance.** Nos casos da sonda todos os commits estavam no PR mesclado, e nenhum trabalho se perdeu. Bloqueia porque o PR afirma que só segura mais e segue sem o rótulo de afrouxamento.

**A1, sugestão.** No `ler_nos_dois`, sem erro na primeira leitura, fazer sempre a segunda e devolver o rc dela, com a saída da primeira se houver. Testei essa forma: as cópias das sondas S1 a S3 voltam a ficar, e com o índice íntegro continuam saindo. Falta o teste com o dano longe do HEAD, em worktree e em clone de branch já existente, com mutante. O teste atual não vê o defeito porque faz falhar toda leitura com o índice.

**Ordem das leituras, conferida em clone pela sequência real de comandos.** Está certa.

| Caso | Depois da última consulta, na develop | Neste PR |
|---|---|---|
| `limpar`, PR mesclado | commits e índice, sem status | config, status, commits, índice e submódulo |
| `varrer --apagar`, PR mesclado | commits e índice, sem status | config, status, commits, índice e submódulo |
| `limpar` e `varrer --apagar`, sem PR mesclado | config, status, commits e índice | a mesma ordem |

**Tabela por comando do corpo do PR.** Bate com o código. A medida do `log -g` não bate (A2).

**Ler das duas formas, em vez de só pôr a opção no `BLINDADO`.** Decisão certa: só com a opção, o erro do índice deixaria de segurar. O defeito está em pular a segunda leitura, não na escolha.

**Os três arquivos fora da lista do pedido.** São necessários: `v052-limpar-submodulo.json` muda só o trecho procurado e mantém a guarda, `v049-copia-rele-status-2.json` é a continuação da spec nova, e `test_testes_tocados.py` só registra o teste novo. O PR fica dentro do limite de 150 linhas.

**Custo.** Uma rodada de `varrer --seco` nas cópias reais, 115 entradas, com a máquina carregada. As três versões dão 34 que sairiam e 81 que ficam. O tempo total fica abaixo do limite de 20% do PR; a CPU sobe mais.

| Versão | Tempo total | CPU |
|---|---|---|
| develop | 102,3 s | 32,7 s |
| este PR | 111,0 s (+9%) | 41,1 s |
| com a correção sugerida | 114,1 s (+12%) | 47,8 s |

**Testes.** Os 13 novos passaram na minha cópia. A suíte e a mutação são as do CI deste commit. Todo apagar foi em pasta descartável.
