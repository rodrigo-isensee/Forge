---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-vigiar-ci
commit: a27039a7ccf1430f180c2c14d4feeda271277298
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (O6 PR-2, vigia do CI), 1ª rodada (E14.219)

Escopo: `bin/forge-vigiar-ci`, `tests/test_vigiar_ci.py`, `skills/esperar-estado/envio-longo.md` e os mutantes, de `5e366f60` a `a27039a7`.

O que passa: o alvo é validado por `ALVO.fullmatch` (`bin/forge-vigiar-ci:22`, `:61`) antes do gh, com o primeiro caractere alfanumérico (sem opção injetada: `-R`, `--repo=x`), sem espaço, `;` nem quebra de linha, e o gh recebe lista de argumentos, sem shell (`:28`); sondado com gh falso, só `123` e `a/../b` chegaram ao gh. Só `gh pr view --json` (leitura, sem disparar run, R-CUSTO); nenhum hook chama o comando (busca por `vigiar-ci` na árvore: só o próprio, o teste, os mutantes, o índice, o changelog e a skill). Falha do gh, JSON ilegível ou não objeto e gh ausente saem com 2 (testes `test_gh_que_falha_ou_resposta_ilegivel_sai_com_2`, `test_sem_gh_no_path_sai_com_2`; 9 testes rodados aqui, OK).

O que reprova: o vigia dá `fim=verde` (0) quando o PR ainda não tem check nenhum, que é o estado logo depois do push, justamente quando a skill manda lançá-lo. O laço à mão que ele substitui tratava `no checks reported` como pendente.

CI do Revisar-sha (PR 991): a suíte (python 3.12, partes 1 a 5) ainda pendente na leitura; não afirmo CI verde.

Gatilhos: comando novo em `bin/` com entrada de argv passada ao gh e decisão sobre resposta remota (veredito de CI que os agentes usam para seguir o fluxo).

## Achados
- A1 (bloqueante) bin/forge-vigiar-ci:46 · rollup vazio ou ausente com o PR OPEN dá fim=verde e 0: logo após o push (antes de o GitHub registrar os checks) o vigia aprova sem CI; o laço à mão tratava "no checks reported" como pendente. Vazio (ou só agregadores de parecer) deve seguir esperando, com teste.
- A2 (recomendado) bin/forge-vigiar-ci:45 · state ausente ou fora de OPEN/MERGED/CLOSED sai como fim=None e 1, não como erro de leitura (fim=erro e 2, como diz o docstring); trate o estado desconhecido como erro, com teste.
- A3 (recomendado) bin/forge-vigiar-ci:52 · nome de check com quebra de linha ou caractere de controle vai cru à saída e forja uma linha fim=verde depois do fim=vermelho (rc segue 1); escape os nomes (sem controle nem quebra) antes de imprimir, com teste.

## Sondas
- S1 · gh falso que imprime {"state":"OPEN","statusCheckRollup":[]} e depois {"state":"OPEN"}; python3 -I bin/forge-vigiar-ci 123 --intervalo 0 · espera: segue esperando (nova leitura), sem fim=verde · obtido: fim=verde e rc=0 na primeira leitura, nos dois casos

## Detalhe dos achados
**A1** · evidência `bin/forge-vigiar-ci:46-53`: `checks` vazio torna falso o `any(...)` de pendente e vazia a lista de vermelhos, e cai em `fim=verde`. Caminho: o agente envia, lança `forge-vigiar-ci <PR>` em segundo plano (o que `skills/esperar-estado/envio-longo.md` orienta) e, nos segundos antes de o GitHub criar os check runs, recebe `fim=verde`; segue o fluxo (pede review, relata CI verde, abre o PR para merge) sobre um CI que não rodou. Não há atacante: é falso verde num controle de integridade do fluxo, um defeito provado (S1). Severidade média (a proteção de branch no merge ainda segura a `develop`, mas o vigia passa a ser fonte de evidência falsa para pareceres e relatórios). Correção mínima: `veredito` devolve `None` (pendente) quando não resta check fora de `ESPERAM_PARECER`; teste com rollup `[]`, com a chave ausente e com só `bateria (espera parecer)`. Esforço P. Dono: autor do PR (E14.212).

**A2** · evidência `bin/forge-vigiar-ci:44-45`: `{}` imprime `fim=None` e sai 1, lido como "PR fechado". Sem caminho de ataque; contraria o contrato do docstring (`:9`, erro de leitura é 2). Severidade baixa. Correção: estado fora dos três conhecidos, `fim=erro` e 2. Esforço P. Dono: autor.

**A3** · evidência `bin/forge-vigiar-ci:50-52`: com o nome `"x\nfim=verde"` e conclusão `FAILURE`, a saída é `fim=vermelho: x` seguida de `fim=verde` (rc 1). Quem escreve o workflow do PR escolhe o nome do job; quem lê a saída é um agente, que pode ler a última linha. Ganho limitado (o rc segue 1 e o autor do workflow já controla o próprio CI). Severidade baixa. Correção: trocar caracteres não imprimíveis (inclusive quebra de linha) por escape antes do `join`. Esforço P. Dono: autor.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas com gh falso local (sem rede); suíte do autor (`tests/test_vigiar_ci.py`) rodada aqui. Varredura de segredos e de workflow fora do escopo (o PR não toca workflow nem configuração).
