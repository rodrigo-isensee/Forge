---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-2b-head-rotulo
commit: 5a49eab4bc066f3f2125ffb180f274ec862d2430
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049, PR 1254 (FECHAR-2B-HEAD-NOVO-E-ROTULO-EM-LACO), E1.557

## Achados
- A1 (recomendado) bin/forge-fechar:2123 · o --dry-run só ensaia a parada do rótulo: com a base andada sem conflito, sem rótulo e com patch mudado, o ensaio descreve o 2b trazendo a base e o real para. O texto do passo 2b do ensaio (e o cabeçalho, linha 71) podia citar a conferência do patch-id, ou o ensaio repeti-la com o sha_1c.
- A2 (recomendado) bin/forge-fechar:1388 · a linha "pareceres de X valem para Y" sai antes do envio; com o push que falha, o log traz a linha para um head que não chegou ao servidor. Imprimir depois do envio bem-sucedido deixa a medida do PR ("Como medir") sem falso.

## Parecer
Aprovado. 1.ª rodada, instância diferente do autor. Diff `d2dd4dd2..5a49eab4`, 1 commit, 7 arquivos. `bin/forge-fechar` tem 27 linhas de código novas sem comentário (dentro do teto H1) e um comportamento só: o 2b mescla só o head cujo patch foi revisado, e o PR rotulado sai do 2b com o caminho escrito. As duas metades são o mesmo cartão e o mesmo passo.

Desenho contra o cartão e a ordem do dono de 05/12 13h09 (Controlador 13h12, decisão 2a):
- `trazer_a_base` compara o patch-id estável do diff de `merge-base..head conferido` com o de `base..árvore do merge-tree` antes de qualquer escrita. Se for igual, grava "pareceres de <head> valem para <head novo>" e segue; se for diferente, para sem enviar e pede a revalidação pelo delta. As três leituras (`merge-base` e os dois `diff-tree`) param com `die`, sem `|| true`. O patch-id conta o contexto e o caminho, então mudança vizinha ou renomeio pela base param (T1, T2). Edição longe do patch, ou em outro arquivo, passa (T3).
- `arquivos_em_comum` cruza head→merge (o que a base trouxe) com base→merge (o patch da branch), com `--no-renames`, `core.quotepath=on` e `LC_ALL=C`. Assim o renomeio pela base cai em "comum". Sem arquivo em comum, a frase manda avisar o número ao dono e não pede envio, que era o laço. Com arquivo em comum, a frase lista os arquivos e mantém o caminho de trazer a base. Isso bate com a decisão 2a. O "com o PR CLEAN" fica com o agente: o script não lê o `mergeStateStatus`, e a frase o condiciona.
- A leitura que falha em `motivo_parada_2b` sai com 1 (falha fechada) e não cai no caminho "o dono junta". O real e o --dry-run chamam a mesma função, com a árvore do merge-tree e o `sha_1c`.
- O I013-M1 foi realinhado à chamada nova (AR-12), com o mesmo teste.

Testes e mutantes:
- O `tests/test_fechar_2b_head_rotulo.py` roda o script de verdade no ambiente de `test_fechar_rotulo_perdido` e não lê a fonte. O falso `git` só falha `diff-tree` ou `merge-base` sem opção, e o `falha_diff_tree_com` escolhe a leitura pelo sha. Ele não é mais frouxo que o script.
- Teste que cai sem o conserto: com o `bin/forge-fechar` de `d2dd4dd2` e os testes do head, os 7 testes novos dão 12 falhas (todos os subtestes). Com o head, `python3 -m unittest tests.test_fechar_2b_head_rotulo tests.test_fechar_base_andou tests.test_fechar_rotulo_perdido` roda 65 testes, OK.
- Os três testes H4 que usavam o renomeio limpo agora usam `comum_longe`. O renomeio virou o teste de parada (T2). A troca é coerente com a mudança de comportamento declarada em "Riscos" no PR.
- `tests/mutantes/v049-fechar-2b-head-rotulo.json`: 12 mutantes, um por linha de guarda mudada (os três `die`, a comparação, os `return 1` de `patch_de` e `arquivos_em_comum`, o `return 1` da leitura em `motivo_parada_2b`, o `if` da frase) e os dois argumentos de árvore. O limite é de 3 a 16 por spec (qa-testing). Conferi cada um contra o teste citado, sem rodar: cada mutação leva a uma mensagem ou a um caminho que o teste nega. Por exemplo, o FHR-H9 cai no merge da base e esbarra no `ausentes=("comparar o patch")`. O FHR-H6 deixa os dois patch-ids vazios e o T1 mescla. `bin/forge-mutante --conferir --base d2dd4dd2`: "conferidas: o trecho de cada spec do diff está no lugar". Não rodei a mutação: ela é do CI.
- `shellcheck -x bin/forge-fechar`: sem saída.

Fragmento: `changelog.d/v049-fechar-2b-head-rotulo.md`, "Corrigido", com as duas metades. O `CHANGELOG.md` e a versão não foram tocados.

Corpo do PR: ataques T1 a T7 antes do código, cada um com o teste que o prova. Traz "Como medir", o risco da parada nova no renomeio pela base e a classe C (`forge-check pr`: bin/forge-fechar, sensível da catraca). O PR está em rascunho, como pede a melhoria.

CI do head lido em `gh run list --branch melhoria/v049-fechar-2b-head-rotulo`: os runs CI (47546670599), Catraca e Obsoletas de `5a49eab4` terminaram com `success`, sem job fora de success ou skipped. Os commits seguintes na branch (`dc0d7c0b`, `d974bdae`) só acrescentam os pareceres de segurança e QA.

- ci: 5a49eab4bc066f3f2125ffb180f274ec862d2430 verde
