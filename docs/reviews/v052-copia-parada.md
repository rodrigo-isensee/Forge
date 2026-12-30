---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-parada
commit: 503e7170f62d2cee9c15870f2581bee48f479954
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, a parada do `forge-copia` (PR 2030)

## Achados
- A1 (bloqueante) tests/mutantes/v052-copia-criacao-desfaz.json:67 · o CI do head está vermelho: o CD46 (`sem_sinal` do `worktree add`) sobreviveu. A parada agora pede a saída antes de forçar, e o teste declarado passa sem a guarda. Aponte o CD46 para um teste que caia sem ela.
- A2 (recomendado) bin/forge-copia:734 · o comando da versão, no `--instalar`, não passa pelo `encerravel`: na parada, o neto dele segue vivo. O texto da ajuda (linha 174) promete o grupo em qualquer modo. Passe-o pelo `encerravel` ou declare o limite.
- A3 (recomendado) tests/test_copia_parada.py:41 · a `tabela()` compara só o nível do NSpid: processo de outro sandbox com o mesmo número conta como vivo, e o teste fica vermelho à toa. Compare também o `/proc/<pid>/ns/pid` com o do próprio teste.

## Sondas
- S1 · SIGTERM logo após o `worktree add`, sem o `sem_sinal` da linha 605 · espera: nada fica · obtido: ficam a pasta, o registro e a branch; com a guarda, nada fica
- S2 · `componentes` com comando de versão que abre um `sleep 45`, e SIGTERM na ferramenta · espera: neto encerrado · obtido: ferramenta sai pelo sinal e o `sleep` segue vivo (estado S)
- S3 · processos de outros espaços de PID lidos com a regra da `tabela()` · espera: nenhum · obtido: 30 dados como vivos que o `kill` diz não existir

## Parecer
Reprovado por um item só, o A1: não achei defeito na parada que bloqueie, e falta a prova de uma guarda.

**A1.** A guarda continua necessária (S1). O que mudou foi o caminho: antes, a parada matava o git à força; agora ele recebe o SIGTERM primeiro e pode limpar o que fez. É a explicação provável, pela leitura, de o teste declarado passar sem a guarda. Correção mínima sugerida: trocar em `testes` do CD46 o teste atual por `tests.test_copia_criacao_desfaz.Desfaz.test_worktree_parada_em_cada_ponto`, cujo ponto `worktree add` para a ferramenta com o git já terminado e o registro ainda sem nota. A sugestão vem da leitura do teste, não de execução: a `forge-mutante` recusou rodar aqui, com a máquina acima do teto. O autor confirma com `--ids CD46`.

**O que foi conferido**
- A parada alcança só o que esta chamada abriu: o número vem do próprio filho e só vale enquanto ele não foi recolhido. Sem terminal, sai o grupo da sessão aberta; com terminal, só o filho direto, salvo no `post-checkout`. O que ela deixa de alcançar está no A2.
- A pasta de cima só entra na lista se o `mkdir` desta chamada a criou, e só sai por `rmdir`, que recusa a que tem algo.
- O registro só sai se ainda é a pasta aberta na criação.
- Os dois testes mudados seguem provando o que provavam. O do clone recusado ficou mais exigente: a pasta de cima não existe mais. O dos dois sinais só abre o `parada`, que saiu de dentro do `inteira`; as afirmações são as mesmas.
- Os limites do corpo do PR conferem com o código, pela leitura. Falta neles o do A2.

**Testes rodados aqui**
- `tests.test_copia_parada`: 19 testes, 1 falha e 1 erro, os dois em `test_quem_o_shell_abriu_antes_da_ferramenta_segue_vivo`. O processo dado como vivo não existia para o `kill`, o que combina com o A3. No CI as dez partes da suíte estão verdes.
- Classes `HookDaCriacao` e `SoODesta` (19 testes) e `Pasta` (10 testes) de `tests.test_copia_criacao_desfaz`: verdes.

**CI do head:** `mutação (specs do diff) (tests/mutantes/v052-copia-criacao-desfaz.json)` vermelho; `teto de pulados` pendente na última leitura; os demais, verdes. Por isso não há linha de prova do CI.

afrouxamento real: não. Nenhuma recusa sai: a criação apaga menos do que é de outro, e a parada encerra mais do que é dela. A isenção nova nos mutantes é do tratador do ensaio, que saiu, e a condição que o substitui tem mutante.
