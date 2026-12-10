---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pendentes-prepush
commit: 2f53d794be93a58a064f57d3cd5a9f901c3b4f26
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (PR 1337, fatia 4 dos mutantes pendentes do pre-push)

Etapa E1.1046, rodada 1, sobre o head `2f53d794` (item E1.1041, cartão MUTANTE-SPEC-ANTIGA-ANCORA-FORA-DA-FONTE). Classe T.

- ci: 2f53d794be93a58a064f57d3cd5a9f901c3b4f26 verde via 0235d3dd06ba78e5e80a31f5d223541caf96e538

O run 48153413472 de `0235d3dd` fechou verde: suíte 10/10, instalação, bateria (passos, python 3.14, verificações longas, pareceres), catraca e teto de pulados. O diff `2f53d794..0235d3dd` muda só `docs/qa/` e `docs/reviews/` (G3.7), então a árvore de código é a do `commit:`. Antes dele, o run 48138631323 de `2f53d794` caiu só na parte 2/10 (`test_semaforo_rodada`, tempo, alheio ao diff), e o run 48150532554 do descendente `1e29349a` (só `docs/qa/`) caiu só na parte 3/10 (`test_folga_anon_kernel`, medida de memória do runner, alheio ao diff). Os dois são testes de tempo e de medida, cada um verde no outro run.

## O que foi revisado
Diff `b0916f1d..2f53d794`, 5 arquivos, +12 -15, sem código: `tests/mutantes/lote-m8-hook.json:9-10`, `tests/mutantes/z075-prepush-relogio.json:9-10,19-20`, `tests/mutantes/prepush-projeto-trava-2.json:17-18,27-28`, `tests/fixtures/mutantes-pendentes.txt` (5 linhas a menos) e o fragmento `changelog.d/v049-pendentes-prepush.md`. Os hooks do dono ficam fora do diff (`git diff --quiet b0916f1d 2f53d794 -- .githooks templates/projeto/.githooks`: sem diferença).

## Conferência
- Cada `de` novo aparece uma vez só na fonte, e o `para` não aparece nenhuma (contagem por script no head): `lote-m8-hook.json` em `.githooks/pre-push:272` (o `base_dev=` sob o comentário da ref remota); as duas de `z075-prepush-relogio.json` em `.githooks/pre-push:632-633` (`gravar_duracao`, não a cópia de `.barrados`); as duas de `prepush-projeto-trava-2.json` em `templates/projeto/.githooks/pre-push:280` (`FORGE_PREPUSH_ESPERA`, a variável que `test_espera_invalida_recusa` exercita, não `limite` nem `prazo_reg`).
- Cada `para` muta a mesma coisa de antes: só o prefixo de contexto entrou nos dois lados.
- `bin/forge-mutante --conferir --base b0916f1d`: "o trecho de cada spec do diff está no lugar". `--conferir --todas` não cita nenhuma das 3 specs; o que ele lista são as 24 linhas que seguem na lista de pendentes e os ids repetidos de outras specs, anteriores ao PR.
- A lista é catraca (AR-12): só encolhe. Não afrouxa regra.
- Mutantes: a rodada local foi recusada pelo semáforo da máquina (load1/nproc acima do teto 0.75, "Nada foi executado"), em três tentativas. Sem contornar a trava, cito as sondas S1 a S5 do autor no PR: 4 morreram e o da guarda `-O` de `.githooks/pre-push:633` ficou sem veredito, porque o teste declarado pula.

## Testes afetados, um por vez (FORGE_SUITE_PROCS=1)
- `tests.test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes`: OK.
- `tests.test_pre_push_afetados.PrePushAfetados.test_base_e_a_ref_remota_mesmo_com_branch_local_de_mesmo_nome`: OK.
- `tests.test_pre_push_trava.PrePushTrava.test_duracoes_que_e_link_nao_e_seguido`: OK.
- `tests.test_pre_push_trava.PrePushTrava.test_duracoes_de_outro_dono_nao_e_tocado`: OK (skipped=1, "sem chown: uid fora do namespace").
- `tests.test_prepush_so_docs.TravaDaChecagem.test_espera_invalida_recusa`: OK.

## Checklist
Faz o que o cartão pede, nem mais nem menos (1). Respeita `R-NEUTRO`, `R-VERIFY` e a fonte do dono sem edição (2). O commit está em Conventional Commits e cita a etapa (9). Sem guarda nova nem mudada, então sem mutante a declarar. Tamanho H1: zero linhas de código. Fragmento de changelog presente.

## Achados
- A1 (recomendado) .githooks/pre-push:633 · A guarda `-O` (arquivo de outro dono) não tem mutante com veredito em lugar nenhum: o teste declarado em tests/mutantes/z075-prepush-relogio.json pula fora do root, e o runner do CI não é root. Cartão: um teste que prove o ramo sem chown, como o autor propõe no PR.

## Parecer
Aprovado. As 5 âncoras voltam a uma ocorrência no bloco da guarda certa, sem tocar a fonte do dono, e a lista de pendentes encolhe 5 linhas com o `ConferirTodas` verde. O A1 é anterior ao PR e não bloqueia (`R-REVIEW`): a âncora está certa, o que falta é um teste que rode sem root.
