---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-hook-disable-auto
commit: 4479c2e3b78ee33b8cd3b75903d8269c46c5ec4a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (HOOK-DISABLE-AUTO, #969, E14.58), 1ª rodada completa

Gatilhos: hook de controle (`hooks/parecer.py`, portão de merge do `gh pr`, R-REVIEW e R-MAIN pelo GH-MERGE-ADMIN de `hooks/conformidade.py:3930`), R-QA (mutantes).

- ci: 4479c2e3b78ee33b8cd3b75903d8269c46c5ec4a verde

## Resumo
- Lido: o PR inteiro (`origin/develop...4479c2e3`) e o delta da volta 1 (`897d2036..4479c2e3`). O merge da develop `de19dffc` não resolve conflito (`git show --remerge-diff` vazio) e não toca `hooks/parecer.py`. O delta traz A1 (`test_hooks_desarma_auto` em `FORGE_CHECK` e `REAPROVEITAM_O_LOTE`, `bin/forge-testes:167` e `:173`) e A2 (`hooks/parecer.py:494`: `desarma_o_auto` também recebe as opções entre `pr` e `merge`), mais a fixture `pr-merge-desarma-auto-admin-antes-do-merge-bloqueia` e o mutante M9.
- Ameaça: o agente põe `--disable-auto` numa linha que o gh executa como merge e passa sem `forge-check pr` verde (R-REVIEW), ou com `--admin` e sem a recusa do GH-MERGE-ADMIN (R-MAIN), que só age quando `analisar` devolve `prmerge`.
- O gh só deixa de mesclar quando `--disable-auto` termina verdadeiro (o desarme retorna antes do merge; `--auto`, `--disable-auto` e `--admin` são mutuamente exclusivos). Assim, a leitura erra para o lado frouxo só se o hook vir a palavra ligada e o gh não. Isso acontece por valor de opção, pela última ocorrência, depois de `--`, em grupo curto ou com opção antes do subcomando. Todos esses caminhos dão `prmerge` ou não chegam ao merge no gh.

## Detalhe
- **Valor de opção:** `MERGE_PR_COM_VALOR` (`hooks/parecer.py:87`) traz as opções com valor do merge do gh (`-b`, `--body`, `-F`, `--body-file`, `-t`, `--subject`, `-A`, `--author-email`, `--match-head-commit`) e a persistente `-R`/`--repo`. As 9 sondas em que `--disable-auto` é o valor de cada uma dessas opções dão `prmerge`, inclusive `gh pr -R --disable-auto merge 7`.
- **Última ocorrência e booleano:** `--disable-auto` seguido de `=false`, `=0` ou `=f` dá `prmerge`. `--auto=T` e `--admin=TRUE` dão `prmerge`, porque `bandeira` compara em minúsculas com `VERDADE`. `--disable-auto=true` sozinho dá `prmerge`, uma forma mais estrita que o gh. `gh pr --disable-auto=false merge 7 --disable-auto` dá desarme, e no gh também vale a última ocorrência.
- **Forma duvidosa:** `-- --disable-auto`, `-sb --disable-auto` e `-Ro/r` colado dão `prmerge` (`hooks/parecer.py:359`).
- **A2, opção antes de `merge`:** `gh pr --admin=true merge 7 --disable-auto` e `gh pr --admin=1 …` dão `prmerge`. `gh pr -b x merge 7 --disable-auto --admin` também dá `prmerge`. `gh pr --admin merge …` e `gh --admin pr merge …` (sem `=`) dão None pelo laço já existente (`hooks/parecer.py:475`, `leva_valor`, E168.9), e não pelo desarme: o cobra toma `merge` como valor de `--admin` e o gh não chega ao merge. O resultado é o mesmo da develop.
- **GH-MERGE-ADMIN:** o desarme só sai quando `--admin` está desligado na leitura de `bandeira`. Os casos que `usa_admin` pegaria e o desarme deixa passar (`--admin=false`, `--body --admin`) são desarmes também no gh, e nada é mesclado.
- **Programa por expansão** (`hooks/conformidade.py:2615`, `gh_de_merge_ou_api`): `$X pr merge 7 --disable-auto` deixa de ser recusado. Procurei uma expansão do gh que fizesse o merge acontecer. O `--disable-auto` literal vem depois da expansão, então ele é a última ocorrência. Uma opção com valor no fim da expansão sobra com dois posicionais (`merge` e `7`), e o gh recusa por excesso de argumentos. Não achei caminho. Um programa que não é o gh já passava com qualquer argumento, então a mudança não abre classe nova.
- **Comentário e encadeamento:** o `#` vira comentário no leitor do hook (`hooks/_comum.py:561`), então `gh pr merge 7 # --disable-auto` segue como merge. A linha com `&&` ou `;` é lida comando por comando.

Testes: `tests.test_hooks_desarma_auto` passa no head (2 testes, OK). Os 2 testes do A1 em `tests.test_testes_tocados` passam. `bin/forge-mutante` em `tests/mutantes/v048-hook-disable-auto.json` matou M1-M8 e em `tests/mutantes/v048-hook-disable-auto-2.json` matou M9. A suíte inteira é a do CI do head (linha `ci:` acima).

## Riscos aceitos e ferramentas
Nenhum risco aceito. A revisão foi estática, com sondas locais (`analisar` chamado direto, biblioteca padrão) e sem rede. Não rodei o gh real com merge. Faltam no PATH, como lacuna: o varredor de segredos, o SAST, o auditor de dependências, os linters de workflow e o varredor de imagens. O diff não toca dependência, workflow nem segredo.
