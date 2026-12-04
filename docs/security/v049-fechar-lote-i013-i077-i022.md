---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-lote-i013-i077-i022
commit: 22ae29f985a1b80615d7a34768e2462f1fc6ec74
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049, lote do forge-fechar I-013 e I-077 (E1.250), PR 1191, 1.ª rodada

**Afrouxa: não.** Gatilhos: controle do Forge (`bin/forge-fechar`: guarda do 2b, parada do passo 4, avanço de ref local antes do passo 1).

Etapa E1.267. Lido: o diff inteiro `cc4aec78..22ae29f9` (`bin/forge-fechar`, os dois testes novos, o ajuste de `tests/test_fechar.py`, as specs de mutantes e o fragmento) e, no código, o contexto que ele toca: `remoto_exato`, `buscar_de`, `merge_para_o_1c`, a montagem de `$lista` e as recusas do passo 3 (`bin/forge-fechar:2242-2258`). CI do head 22ae29f9 todo verde (run 47383183728: as 10 partes da suíte, instalação, catraca), só `bateria (espera parecer)` pendente, que espera este parecer. Aqui: `tests.test_fechar_rotulo_perdido` e `tests.test_fechar_1c_branch_aberta`, 14 testes, OK; mutantes não rodados por mim (são do QA).

## Ataques da descrição
- A1 cai: o 2b para só pelo rótulo lido pela API e pelo nome exato (`bin/forge-fechar:1372-1373`, `grep -qxF`); o título não entra. Prova: `test_sem_o_rotulo_o_2b_traz_a_base_como_antes`.
- A2 cai: a leitura que falha para (`:1372`, `|| die`). Prova: `test_leitura_dos_rotulos_que_falha_para_o_2b`.
- A3 cai: `catraca_parada_no_rotulo` (`:645-647`) só aparece num `die` (`:2344-2346`); um check com nome forjado só faz parar ou deixar de parar (volta à espera de antes), e o merge segue exigindo `catraca` em success e todo check-run verde no passo 6 (`:1220-1234`). Parar sem esperar o rótulo não abre merge sem ele.
- A4 cai: a parada precoce é o lado seguro; com `--esperar-rotulo` a regra nova não roda (`:2344`). Prova: `test_com_esperar_rotulo_a_espera_continua`.
- A5 cai: o avanço só roda com a branch local (`so_remota=0`), fora de qualquer worktree deste repositório (`:2142`, a principal incluída, que o `--porcelain` lista com a linha `branch`), só por fast-forward (`:2144`) e com `update-ref` preso ao sha velho (`:2145`); não muda o código de worktree em uso. Roda depois do `--dry-run` e do `--limpar` (que saem antes, `:2022` e `:2112`) e antes do `forge-check pr` (`:2203`), que confere os pareceres em `refs/heads/$ref`, já no sha novo; o passo 2 relê o servidor. Provas: `test_local_divergente_nao_avanca_e_para_no_passo_2`, `test_branch_usada_por_uma_arvore_nao_avanca`.
- A6 cai: o commit que falta vem por `buscar_de` (`:777-786`, fetch por sha, sem ref nova nem FETCH_HEAD); sem ele o `merge-base --is-ancestor` falha e nada avança.
- I-216: o `merge_para_o_1c` do `--dry-run` (`:1990`) só usa a base local e grava um commit solto (sem ref, sem rede), igual ao passo real.
- FECHAR-NUNCA-AUTO intacta: o diff não toca a recusa da cópia velha (`:477-488`) nem a exigência de todo check-run verde (`:1220-1234`).

## Achados
- A1 (bloqueante) bin/forge-fechar:1370 · rotulo_no_pr_aberto lê o rótulo só do 1.º PR OPEN da lista do passo 3, que traz fork e outra base; com um PR de fork mais novo do mesmo nome de branch, o 2b envia head novo e o afrouxa-regra do PR próprio perde a validade (S1).

## Sondas
- S1 · ambiente de test_fechar_rotulo_perdido; PRs OPEN 8 (fork, sem rótulo) e 7 (afrouxa-regra); base anda 1 commit; forge-fechar p1 --ref melhoria/x · espera: rc 1 no 2b, head remoto igual · obtido: H4 enviou o merge (head remoto mudou), rc 1 no passo 3

## Detalhe dos achados
**A1.** Evidência: `bin/forge-fechar:1370` (`awk '$2=="OPEN" {print $1; exit}'`), chamado em `:1360`, antes das recusas do passo 3 (`:2251` mais de um OPEN, `:2256` fork, `:2257` base diferente), que só rodam depois do `conferir_base` (`:2249`). Caminho: qualquer conta do GitHub abre, de um fork, um PR com a mesma branch `melhoria/<x>` (o próprio script reconhece o caso em `:2256`); `gh pr list --head` o devolve na frente do PR próprio, o 2b lê os rótulos do fork (nenhum), traz a base, envia o head novo e só então para no passo 3. O mesmo vale para um segundo PR do próprio repositório, sem rótulo, para outra base. Ganho: derruba o rótulo do dono a cada rodada (o I-013 volta pela porta do fork); o merge sem o rótulo continua impedido pela catraca, então é perda de disponibilidade, não bypass. Severidade: baixa; bloqueia porque é exatamente a propriedade que este item promete (FECHAR-2B-SEM-ROTULO-PERDIDO), num controle com gatilho. Correção mínima: antes de `trazer_a_base`, parar quando a lista tiver mais de um PR OPEN, ou um OPEN de fork ou com base diferente de `$alvo` (as recusas do passo 3, antecipadas), ou, no mínimo, ler os rótulos de todo PR OPEN da lista e parar se qualquer um tiver `afrouxa-regra`; teste com dois OPEN, o rotulado em 2.º, e o mutante da linha nova. Dimensão nova da matriz do 2b: quantidade e origem dos PRs abertos da branch. Esforço: P. Dono: o autor do E1.250.

Fora de achado: a guarda de worktree em `:2142` é `! git worktree list ... | grep -q`; com `pipefail`, uma falha do `git worktree list` (ou SIGPIPE) conta como "nenhuma árvore usa" e falha aberta. Sondei 240 vezes num repositório com 55 kB de lista de worktrees: nenhuma falha, então não é achado. Ler a lista numa variável e parar se a leitura falhar fecharia o caso.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff e do contexto, os dois módulos de teste novos (14, OK), a sonda S1 (teste descartável fora da branch, com o ambiente de `test_fechar_rotulo_perdido`) e a sonda da guarda de worktree. Sem varredura de segredos nem de workflows: o diff não toca workflow, dependência nem configuração.
