---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-dryrun-copia-da-branch
commit: 9dea3c61a08b455761e67951295d3d724d189068
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (E1.400, PR 1212)

Primeira rodada, sobre o código do head 9dea3c61 (diff b75f9f54..9dea3c61). O commit 6444774d só traz o parecer de review.

## Gatilhos
Gatilhos: controle do fechamento (forge-fechar, conferência de lugar antes do passo 1), guarda com mutante (spec nova e M4 realinhado).

## Conferência
- Conferência movida, não reescrita: a condição de FECHAR-COPIA-CERTA vai para `parar_na_copia_da_branch` (bin/forge-fechar:2007-2012) com o mesmo teste (`pwd -P` da árvore + `/.git` igual à pasta comum e `sem_limpar=0`) e a mesma mensagem, que sai pelo `die` (rc 1). A rodada real chama a função no mesmo lugar e sob a mesma guarda de antes (:2211, dentro do `if` de :2203). Nada mudou de ordem nem de condição.
- O ensaio não passa onde o real para: o `--dry-run` (:2014) calcula a árvore com a mesma expressão `git worktree list --porcelain | awk` de `arvore_lock` (:2201), antes de criar a branch local do 1c. Assim, no caso sem branch local, as duas leituras dão vazio e as duas seguem. `test_dry_run_na_copia_da_branch_para_como_a_rodada_real` (tests/test_forge_fechar.py:823) confere que o rc e o stderr do ensaio e da rodada real são iguais e que nenhum comando foi chamado.
- O real não passa onde o ensaio para: a rodada real não mudou, e `CopiaCerta` em `tests.test_fechar_ci_topo` continua no CI. A guarda nova só acrescenta uma parada ao ensaio e não abre caminho para nenhuma execução: o `--dry-run --limpar` sai antes (:1997-2001), e com `--sem-limpar`, de outra cópia ou com a branch numa worktree ligada, segue (os 3 testes de :834-849).
- Árvore vazia: `cd ""` fica na pasta corrente, que na cópia principal casaria com a pasta comum. O retorno antecipado de :2008 impede esse falso positivo, e M1 o guarda (`test_dry_run_de_outra_copia_segue`).
- M4 de `tests/mutantes/v0481-fechar-ci-topo.json`: troca `$arvore_lock` por `$1` no `de`/`para`. Agora a mutação desliga a condição na função, ou seja, nos dois chamadores, e o teste dela continua sendo `CopiaCerta.test_copia_principal_na_branch_para_antes_do_passo_1` da rodada real. A guarda antiga segue guardada, e a M6 da spec nova cobre ainda a remoção da chamada real.
- Afrouxa: não. Nenhuma conferência do fechamento saiu ou foi enfraquecida; o delta só acrescenta uma parada ao ensaio.
- Teste novo rodado no head: `tests.test_forge_fechar.DryRunNaCopiaDaBranch`, 4 OK. Nenhum mutante rodado nesta máquina (os da spec rodam no CI diário).
- ci: 9dea3c61a08b455761e67951295d3d724d189068 verde
  Run 47497036587 (CI), Catraca e Obsoletas em success no 9dea3c61. No 6444774d (só o parecer de review) o CI também passou, com pendente apenas `bateria (espera parecer)`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, o teste novo e os checks do PR. O delta não mexe em segredo, workflow nem dependência, então a varredura de segredos e a de workflows não se aplicam.
