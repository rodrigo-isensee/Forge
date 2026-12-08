---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-promover-dryrun
commit: 12071320efb9f348992b3119168d981f9f996d03
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049, fechar --promover --dry-run (C1, E1.913)

Escopo: PR 1309 no head 12071320, diff contra develop (ac3cf44d): `bin/forge-fechar` (+12 linhas, só o bloco `seco=1` com `--promover`), `docs/fechamento-integrador.md` (uma frase), fragmento do changelog, `tests/test_fechar_promover_dryrun.py` e `tests/mutantes/v049-fechar-promover-dryrun.json`.

## Gatilhos
Gatilhos: script de controle do fluxo de release (promoção develop para homolog).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Os 7 ataques da seção C1 do lote, conferidos contra o código e o teste:

1. Recusa do P2: `bin/forge-fechar:2118` chama a mesma `conferir_1c` (`bin/forge-fechar:1573`) da rodada real; rc diferente de 0 vira `die` com a saída do `--conferir-ref` e "nada foi aberto nem mesclado". Teste `test_p2_que_recusa_para_com_1_e_a_saida_do_conferir_ref`.
2. P2 promovível: P3 a P6 seguem só impressos e o bloco sai com 0 (`bin/forge-fechar:2125`); nenhuma chamada ao gh falso. Teste `test_p2_promovivel_imprime_os_seis_passos_e_sai_com_0`.
3. Sem a origin/homolog local: `bin/forge-fechar:2115` para antes do script com o `git fetch origin homolog` que resolve. Teste `test_sem_origin_homolog_para_com_o_fetch_que_resolve_sem_rodar_o_script`.
4. Script ausente e prazo: a regra de `conferir_1c` (arquivo ausente, rc diferente de 0 e o 124 do `timeout 300`), reusada sem mudança. Teste `test_script_ausente_para_com_1`; o prazo não tem teste novo, como diz o brief.
5. Caminho real: o diff de `bin/forge-fechar` só toca o bloco `if [ "$seco" = 1 ] && [ -n "$promover_sha" ]` e um comentário de cabeçalho; `promover_marca` e `promovivel` ficam iguais. Teste `test_sem_dry_run_o_real_segue_parando_no_p2`.
6. Sha mal formado: a regra de 40 hex (`bin/forge-fechar:280`) recusa antes; sha de 40 hex que não é commit (inexistente ou blob) cai em `git cat-file -e "<sha>^{commit}"` (`bin/forge-fechar:2113`) sem rodar o script. O sha só entra no git como argumento, já validado: sem injeção de opção nem de comando. Testes `test_sha_mal_formado_ou_sem_commit_recusa_sem_rodar_o_script` e `test_o_sha_e_um_blob_nao_um_commit`.
7. Só leitura: o delta não acrescenta fetch, push, gh nem escrita; o `--conferir-ref` é só leitura e sem busca (`scripts/promover-homolog.py:207`). Teste `test_dry_run_nao_grava_nada` (refs, árvore e servidor iguais, com P2 que passa e que recusa).

O que roda no P2 do `--dry-run` é o mesmo conteúdo conferido da rodada real: `blob_promover` (`bin/forge-fechar:506`) prende os bytes do promover-homolog ao blob da origin/develop, e `FORGE_PROMOVER` só vale com `FORGE_FECHAR_TESTE=1`. O `alvo=homolog` (`bin/forge-fechar:2117`) só muda o texto da recusa e o bloco termina em `exit 0`. A busca da origin/develop feita por `copia_da_develop` antes de tudo, também no `--dry-run`, é anterior a este PR e documentada no próprio script; fora do delta.

Testes rodados aqui (um módulo, FORGE_SUITE_PROCS=1): `tests.test_fechar_promover_dryrun`, 8 testes OK. A suíte inteira: CI do PR 1309 no head 12071320, todos os jobs verdes (a instalação de ponta a ponta inclusa); pendente só o "bateria (espera parecer)", que espera os pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do diff e dos chamadores (`conferir_1c`, `promovivel`, `copia_da_develop`, `conferir_ref`); nenhuma ferramenta de varredura se aplica ao delta (sem dependência nem workflow novo).
