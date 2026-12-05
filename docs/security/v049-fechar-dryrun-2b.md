---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-dryrun-2b
commit: cfb47498602ea9ae7d2d843909f1e47a316dce10
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (E1.445, PR 1217, fechar --dry-run no 2b; revalidação por delta)

- ci: cfb47498602ea9ae7d2d843909f1e47a316dce10 verde
- CI run 47508449730 (CI) e 47508449743 (Catraca) em success no head cfb47498. `catraca` e `catraca (conferência)` estão em success. Teste afetado rodado aqui: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_fechar_rotulo_perdido` · 13 testes, OK. Nenhum mutante rodado nesta máquina (brief; os da spec rodam no CI).

## Gatilhos
Gatilhos: controle de fluxo do fechamento (bin/forge-fechar, passo 2b e a recusa pelo rótulo afrouxa-regra).

## Detalhe dos achados
Sem achado de segurança. Delta lido: `forge-check parecer delta docs/security/v049-fechar-dryrun-2b.md`, intervalo 8752c68d..59c70d82. No domínio está só `tests/test_fechar_rotulo_perdido.py`. Fora do domínio: `tests/mutantes/v049-fechar-dryrun-2b.json`, lido assim mesmo porque o brief pergunta pelo D2B-M4. Os commits do autor no intervalo 3a1483b7..cfb47498 são 8ba18b70 e cfb47498. Depois do cfb47498 só há pareceres de outros portões, em docs/.

- **O controle não mudou.** `git diff 3a1483b7 cfb47498 -- bin/` está vazio. O ensaio_2b (bin/forge-fechar:1411-1420) e a recusa do 2b real seguem como lidos na rodada 1.
- **Testes novos fecham a falha.** `test_dry_run_lista_de_prs_que_falha_para` (sonda S1) e `test_dry_run_contagem_da_base_que_falha_para` (sonda S2) estão em tests/test_fechar_rotulo_perdido.py:111-135. Ambos pedem rc 1, a frase do ensaio, nenhum `[2b]` e nada criado nem mesclado. Isso cobre os ramos `return 1` de :1416 e :1417, que estavam sem teste. Os dois passam aqui.
- **Mutantes.** D2B-M5 cobre :1413, D2B-M6 cobre :1416 e D2B-M7 cobre :1417; cada um aponta um teste que mata o mutante pelo rc. O D2B-M4 saiu da spec. O I013-M1 (tests/mutantes/v049-fechar-i013.json:2) tem o mesmo `de`, o mesmo `para` e o mesmo teste, então a guarda do 2b real continua coberta.
- **Sem expectedFailure, sem skip, catraca intacta.** O diff não tem `expectedFailure` nem `skip`. A S3 ficou só como comentário (:136-138), sem teste vermelho nem pulado. Nenhum caminho de `PROTEGIDOS` (tests/catraca.py) mudou. O PR não tem rótulo.
- **Afrouxa: não.** Só entraram testes e mutantes. Nenhuma guarda perdeu cobertura.
- **S3 (dois PRs abertos), sem impacto de segurança.** Foi cortada para o PR2 do desenho v049-fechar-dryrun-diverge. O ensaio só informa: o controle continua no 2b real e na catraca, como já dizia a rodada 1.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Fiz revisão estática do delta e rodei o teste afetado. Não rodei varredura de segredos porque o delta não traz credencial nem configuração.

## Rodada 1 (histórico, 8752c68d, aprovado)
CI run 47506018796 (CI) e 47506018793 (Catraca) em success no head 8752c68d. Teste afetado: `python3 -m unittest tests.test_fechar_rotulo_perdido` · 11 testes, OK.

### Detalhe dos achados da rodada 1
Sem achado de segurança. O que foi conferido no diff 086cb87f..8752c68d:

- **O ensaio só lê.** `ensaio_2b` (bin/forge-fechar:1411-1420) chama só `ler "$gh" pr list` (:1414) e, pelo `motivo_parada_2b`, `rotulo_no_pr_aberto` (:1424), que faz `ler "$gh" pr view --json labels` (:1428). Nenhum push, `pr create`, `pr merge`, `pr edit` nem rótulo. Ele é chamado no bloco do `--dry-run` (:2063), depois do 1c e antes dos `passo` que só imprimem. Escreve só as variáveis globais `lista` e `parada`, que o `--dry-run` não lê depois. O `$gh` falso só vale com `FORGE_FECHAR_TESTE=1` (:324-331), como antes.
- **A recusa do 2b real não afrouxou.** Antes: `rotulo_no_pr_aberto && die`. Agora: `parada="$(motivo_parada_2b "$msg")" || exit 1` e `[ -z "$parada" ] || die` (:1394-1395). Passei pelos três ramos. Sem PR aberto (`n_pr` não numérico) ou sem o rótulo, o comportamento é igual: segue para o `trazer_a_base`. Com o rótulo, para com a mesma frase e rc 1. Se a leitura falha, o `die` roda na subshell e sai com 1, e o `|| exit 1` mantém rc 1 antes de qualquer envio. `parada` não é `local`, então o rc da substituição não se perde. A recusa antecipada de vários PRs abertos, fork ou outra base (:1390-1393) continua antes do predicado e não mudou.
- **Leitura igual à do real.** O `pr list` do ensaio (:1414) tem os mesmos argumentos e o mesmo `--jq` das leituras reais (:1500, :2168, :2305). O rótulo vem do mesmo `rotulo_no_pr_aberto`.
- **Auxiliar pela cópia conferida.** O diff não toca no `promover`, no `blob_conferido` nem no `RODAR_CONFERIDO` (:446-495). O 1c, real e do ensaio, continua rodando o promover-homolog pelos bytes cujo blob confere com o da origin/develop (:1480).
- **Afrouxa: não.** A recusa real ficou igual ou mais rígida. O `--dry-run` passa a parar onde antes saía 0. Nenhum caminho da lista `PROTEGIDOS` de tests/catraca.py foi tocado e o PR não tem rótulo.
- **Divergência que sobra, sem impacto de segurança:** com dois PRs abertos, o ensaio sai 0 e o real recusa (A2 do review). O ensaio só informa. O controle continua no 2b real e na catraca, então não há ganho para quem ataca. Fica com o cartão do review.

### Riscos aceitos e ferramentas da rodada 1
Nenhum risco aceito. Revisão estática do diff, mais o teste afetado rodado localmente. O `--dry-run` passa a fazer leituras autenticadas no servidor de PRs, o que está documentado em docs/fechamento-integrador.md (preâmbulo e passo 2b) e no comentário de :69-72. Não rodei varredura de segredos porque o diff não traz credencial nem configuração.
