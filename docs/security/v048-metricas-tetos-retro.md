---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-metricas-tetos-retro
commit: c74e3505ccfa2ff6800b39a8c9b41b2ba5071fb9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (MEDIDA-TETOS-RETRO, volta 2, E14.543)

Volta 2 do PR 1027, só o delta 51ad562d..c74e3505 lido por `forge-check parecer delta` (no domínio: `bin/forge-ritmo`; fora: `tests/test_ritmo.py` e `tests/mutantes/v048-metricas-tetos-retro-3.json`, lidos para conferir os três testes novos e M17 e M18). Os commits depois de c74e3505 só tocam pareceres de review e QA. A volta 1 (head 51ad562d, reprovado por A1) fica no git.

- ci: c74e3505ccfa2ff6800b39a8c9b41b2ba5071fb9 verde

## Gatilhos
Gatilhos: execução de processo externo com entrada do usuário (a ref de `--desde` chega ao git).

## Detalhe dos achados
**A1 da volta 1: corrigido.** `bin/forge-ritmo:99-107` agora percorre `rev-list --first-parent --merges --reverse <sha>..HEAD` e fica com o primeiro merge M em que `merge-base --is-ancestor <sha> M` dá 0, que é a correção mínima pedida. A recusa quando `<sha>` já está em `M^1` continua (`bin/forge-ritmo:104`). O teste `test_commit_depois_do_que_sobe_o_teto_ainda_acha_o_merge` reproduz S1 da volta 1 (um commit depois do que sobe, no ramo). Com o `bin/forge-ritmo` de 51ad562d ele falha, e o `test_ramo_que_mesclou_a_develop_ainda_acha_o_merge` também. Com o de c74e3505 os dois passam.

**Texto de outro PR não dá motivo ao teto que subiu: conferido.** Só um merge é lido: o mais antigo da linha principal que contém o commit, ou seja o que o trouxe. Um merge anterior de outro PR não contém o commit e é pulado (`test_merge_alheio_anterior_nao_da_motivo_ao_commit_do_ramo`, sai sem-motivo e rc 1; M18 o guarda). Um merge posterior não chega a ser lido, porque o primeiro que contém o commit já decide. Se o commit estava na linha principal, ele está em `M^1` e o resultado é "" (`test_merge_posterior_nao_da_motivo_a_commit_da_linha_principal`; M17 o guarda). Um commit trazido por um merge anterior sem a marca recebe o corpo desse merge, sem marca, e sai sem-motivo. O merge da `develop` dentro do ramo de tópico fica do lado do segundo pai e não entra no percurso pela primeira linha. Observação fora do delta, igual ao código anterior e sem caminho realista: só um avanço rápido (fast-forward) de um ramo de tópico que mesclou a `develop` poria esse merge na linha principal, e o fluxo (`R-FLUXO`) não deixa isso acontecer, porque a entrada na `develop` é só por merge de PR.

**Resto do delta, sem achado:** os argumentos novos do git (`<sha>..HEAD`, `<merge>`, `<merge>^1`) vêm só da saída do próprio git, em hexadecimal, passados por lista de argumentos sem shell. O subcomando segue só de leitura. Se a ordem do percurso falhar, a falha é fechada: sai mais sem-motivo, nunca menos.

Teste rodado localmente: o módulo `tests.test_ritmo`, 30 testes, OK. A suíte inteira fica com o CI do head (verde).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: revisão estática e os testes novos rodados contra o código antigo e o novo. O varredor de segredos e o SAST não estão no PATH (lacuna registrada). O delta não traz credencial nem configuração.
