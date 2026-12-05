---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-dryrun-2b
commit: 8752c68d01167781988bf0934e00ca672c9c0428
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (E1.436, PR 1217, fechar --dry-run no 2b)

- ci: 8752c68d01167781988bf0934e00ca672c9c0428 verde
- CI run 47506018796 (CI), 47506018793 (Catraca) em success no head 8752c68d; teste afetado rodado aqui: `python3 -m unittest tests.test_fechar_rotulo_perdido` · 11 testes, OK. Nenhum mutante rodado nesta máquina (brief).

## Gatilhos
Gatilhos: controle de fluxo do fechamento (bin/forge-fechar, passo 2b e a recusa pelo rótulo afrouxa-regra).

## Achados

## Sondas

## Detalhe dos achados
Sem achado de segurança. O que foi conferido no diff 086cb87f..8752c68d:

- **O ensaio só lê.** `ensaio_2b` (bin/forge-fechar:1411-1420) chama só `ler "$gh" pr list` (:1414) e, pelo `motivo_parada_2b`, `rotulo_no_pr_aberto` (:1424), que faz `ler "$gh" pr view --json labels` (:1428). Nenhum push, `pr create`, `pr merge`, `pr edit` nem rótulo. Ele é chamado no bloco do `--dry-run` (:2063), depois do 1c e antes dos `passo` que só imprimem. Escreve só as variáveis globais `lista` e `parada`, que o `--dry-run` não lê depois. O `$gh` falso só vale com `FORGE_FECHAR_TESTE=1` (:324-331), como antes.
- **A recusa do 2b real não afrouxou.** Antes: `rotulo_no_pr_aberto && die`. Agora: `parada="$(motivo_parada_2b "$msg")" || exit 1` e `[ -z "$parada" ] || die` (:1394-1395). Passei pelos três ramos. Sem PR aberto (`n_pr` não numérico) ou sem o rótulo, o comportamento é igual: segue para o `trazer_a_base`. Com o rótulo, para com a mesma frase e rc 1. Se a leitura falha, o `die` roda na subshell e sai com 1, e o `|| exit 1` mantém rc 1 antes de qualquer envio. `parada` não é `local`, então o rc da substituição não se perde. A recusa antecipada de vários PRs abertos, fork ou outra base (:1390-1393) continua antes do predicado e não mudou.
- **Leitura igual à do real.** O `pr list` do ensaio (:1414) tem os mesmos argumentos e o mesmo `--jq` das leituras reais (:1500, :2168, :2305). O rótulo vem do mesmo `rotulo_no_pr_aberto`.
- **Auxiliar pela cópia conferida.** O diff não toca no `promover`, no `blob_conferido` nem no `RODAR_CONFERIDO` (:446-495). O 1c, real e do ensaio, continua rodando o promover-homolog pelos bytes cujo blob confere com o da origin/develop (:1480).
- **Afrouxa: não.** A recusa real ficou igual ou mais rígida. O `--dry-run` passa a parar onde antes saía 0. Nenhum caminho da lista `PROTEGIDOS` de tests/catraca.py foi tocado e o PR não tem rótulo.
- **Divergência que sobra, sem impacto de segurança:** com dois PRs abertos, o ensaio sai 0 e o real recusa (A2 do review). O ensaio só informa. O controle continua no 2b real e na catraca, então não há ganho para quem ataca. Fica com o cartão do review.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do diff, mais o teste afetado rodado localmente. O `--dry-run` passa a fazer leituras autenticadas no servidor de PRs, o que está documentado em docs/fechamento-integrador.md (preâmbulo e passo 2b) e no comentário de :69-72. Não rodei varredura de segredos porque o diff não traz credencial nem configuração.
