---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-lote-i013-i077-i022
commit: 22ae29f985a1b80615d7a34768e2462f1fc6ec74
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049, PR 1191 (lote do forge-fechar: I-013 e I-077), E1.265

## Achados
- A1 (recomendado) bin/forge-fechar:1370 · o 2b lê o 1.º PR OPEN da lista sem filtrar base nem fork; as conferências do passo 3 vêm depois. Com um PR de fork de mesmo nome antes do próprio, lê o rótulo errado e o merge enviado invalida o rótulo do próprio. Filtrar `$3==alvo && $5=="false"`.
- A2 (recomendado) bin/forge-fechar:2142 · `! git worktree list | grep` falha aberta: se o `worktree list` falhar, o `!` dá verdadeiro e o `update-ref` pode avançar uma branch que uma árvore usa (índice dela fica divergente do HEAD). Ler a lista numa variável com `|| die` antes do `grep`.

## Parecer
Aprovado. 1.ª rodada, instância diferente da que escreveu a E1.250. Diff `cc4aec78..22ae29f9`: 4 commits, 9 arquivos; `bin/forge-fechar` +39/-2 com o cabeçalho, dentro das 300 linhas que a E1.250 dá ao lote, um commit por cartão. O I-022 ficou fora, como o pedido registra (linha de 14:28 do histórico).

O brief pede quatro coisas, e as quatro estão no código:
- **2b para sem enviar com afrouxa-regra** (`conferir_base`, 1359-1362, e `rotulo_no_pr_aberto`, 1366-1374): em `melhoria/*` com `trazida=0`, o rótulo no PR aberto para antes de `trazer_a_base`, e nada é enviado. A leitura dos rótulos que falha também para, o que é falha fechada. Sem PR aberto, devolve 1 e o 2b segue como antes. Os nomes dos rótulos são comparados pelo nome exato (`grep -qxF`), não por prefixo. O A1 fica para a ordem da leitura em relação ao passo 3.
- **Passo 4 não espera 1800 s por rótulo perdido** (`catraca_parada_no_rotulo`, 646, e o `if` de 2344): o teste só roda sem `--esperar-rotulo` e depois da parada por check vermelho. Conferi os nomes contra `.github/workflows/catraca.yml` (27, 69) e `espera.yml` (57): `catraca (conferência verde, falta rótulo)` é o agregador renomeado e `catraca (espera rótulo)` é o status pendente. O `pending` deste último não conta como "anda", porque a regex de "anda" só aceita `catraca` e `catraca (conferência)`. O rótulo aplicado depois do último push reroda a conferência (`pending`, anda), e o `catraca` verde também anda, mesmo com o agregador renomeado antigo ainda na lista. Fica uma janela curta entre o rótulo aplicado e o job da nova rodada aparecer (concorrência em série) em que a parada pode sair cedo. É para o lado seguro: nada é mesclado, e a mensagem já manda rodar com `--esperar-rotulo`.
- **1c do `--dry-run` confere o merge como o passo real** (1990-1992): passa pelo mesmo `merge_para_o_1c` do passo real (2220). É só local (`merge-tree`, `commit-tree` sem ref), sem busca, e o contrato FECHAR-DRY-RUN-1C continua valendo.
- **Fast-forward só em branch sem árvore** (2140-2150): só fora do modo só-remota, com o sha do servidor diferente do local, e sem árvore que use a branch (a principal entra na lista do `worktree list`). O commit que falta aqui é buscado antes. O avanço é só de ancestral (`merge-base --is-ancestor`), e o `update-ref` vai preso ao sha antigo (o 4.º argumento). Branch divergente não avança e para no passo 2, como antes. O bloco fica depois do `--dry-run`, que não fala com o remoto, e antes do 1c (2220), então o 1c e o `forge-check pr` leem o head do servidor. O A2 fica para a falha da leitura das árvores.
- **Specs realinhadas:** o mutante do H4 em `tests/mutantes/v047-h4-atualiza-branch.json` (um merge da base por cadeia) agora casa com `      if [ "$trazida" = 0 ]; then`, que aparece 1 vez no arquivo (`grep -cF`), na linha 1359. O do 1c do `--dry-run` em `tests/mutantes/v0478-fechar-lote-2.json` troca `$sha_dry` por `$sha_1c`, na linha 1992. Os dois mutantes morrem com os testes de antes. A linha nova do `test_fechar.py` (578) põe a branch numa árvore para o teste antigo do "head local" continuar provando o passo 2, agora que a branch atrás avança.

Guardas: cada linha de guarda nova tem um mutante, 7 em `tests/mutantes/v049-fechar-i013.json` e 6 em `tests/mutantes/v049-fechar-i077.json`. Os testes rodam o script de verdade no ambiente de `test_fechar_base_andou`, sem ler a fonte. Ficam sem mutante só `[ "$so_remota" = 0 ]` e `[ -n "$srv_ref" ]` (2141). O 1.º é equivalente: no modo só-remota, o sha local já é o do servidor. O 2.º cai na busca de um sha vazio, que para.

Rodei aqui só o que o diff toca (ordem do dono de 04/12):
- `python3 -m unittest tests.test_fechar_rotulo_perdido tests.test_fechar_1c_branch_aberta tests.test_fechar_base_andou`: 58 testes, OK (134 s).
- `bin/forge-mutante --processos 1 tests/mutantes/v049-fechar-i013.json`: os 7 morreram (bin/forge-fechar:1360, 1371, 1372, 1373, 2344 duas vezes, 646).
- `bin/forge-mutante --processos 1 tests/mutantes/v049-fechar-i077.json`: os 6 morreram (bin/forge-fechar:1990, 2141, 2142, 2143, 2144, 2146).
- os dois realinhados, cada um pelo `--ids` na sua spec: morreram (bin/forge-fechar:1359 e 1992).
- `shellcheck -x bin/forge-fechar`: sem saída.

CI do head lido em `gh pr checks 1191` (rc=0) no `22ae29f9`: suíte 1/10 a 10/10, instalação, verificações longas, passos, python 3.14, teto de pulados, árvore já provada, catraca e catraca (conferência), todos concluídos e verdes. Os pulados são só os jobs de push na develop. O pendente `bateria (espera parecer)` é o status de espera, fora da conta.

- ci: 22ae29f985a1b80615d7a34768e2462f1fc6ec74 verde
