---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-pesado-git-ponto-unico
commit: b125c99bcf6f3a552a9cc7f71dfe969aacbd38ef
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (GIT-FORA-DO-PONTO-UNICO, E14.427), 1ª rodada

Etapa E14.444. PR #1018, head b125c99b, base develop 1e2ac345. Diff lido por inteiro: `hooks/pesado.py`, `tests/test_hooks_pesado.py` (novo), `tests/mutantes/v048-pesado-git-ponto-unico.json`, fragmento do changelog.

- ci: b125c99bcf6f3a552a9cc7f71dfe969aacbd38ef verde

## Gatilhos
Gatilhos: hook de controle (R-TETO, fila de tarefa pesada), execução de git dentro de hook com ambiente herdado.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido:

- **Ambiente herdado.** `hooks/pesado.py:69-72`: `branch_de` passa por `_comum.git` (`hooks/_comum.py:285`), que delega a `bin/forge-check:636`; lá o ambiente descarta toda `GIT_*` herdada (`rev-parse` não está em `GIT_REDE`), soma `GIT_SEM_TRANSPORTE` e `GIT_VALORES`, e roda com `GIT_NEUTRO` (`bin/forge-check:605`: `core.fsmonitor=false`, `core.hooksPath=/dev/null`). Um `GIT_DIR`, `GIT_WORK_TREE` ou `GIT_CONFIG_*` herdado não troca o repositório lido nem injeta configuração. Prova: `tests/test_hooks_pesado.py` `test_git_dir_herdado_nao_troca_o_repositorio`; rodei os 4 testes novos contra o `branch_de` da base (1e2ac345) e o de GIT_DIR falha com `'melhoria/v0470-de-outro' != 'melhoria/v0481-daqui'` (o teste prova o defeito antigo), e passam no head.
- **Sem gancho e sem espera sem limite.** `core.hooksPath=/dev/null` e `core.fsmonitor=false` vêm do `GIT_NEUTRO`; o limite é `GIT_TIMEOUT_S = 5` (`bin/forge-check:197`). O estouro sobe `TimeoutExpired`, que `executar` (`hooks/_comum.py`, `except Exception` depois de `PrazoVencido`) registra e trata por `falhar_fechado` com `clone_do_forge=True` (`hooks/pesado.py:502`), o caminho de erro interno do ADR 0003; antes, um git preso ficava até o prazo do hook.
- **Falha do git.** `codigo != 0` devolve vazio (`hooks/pesado.py:72`); branch vazia faz `aguardando_o_dono` dar falso (`hooks/pesado.py:89`, `bool(branch)`) e `prioridade` dar `SEM_VERSAO`, o mesmo efeito que o código antigo tinha quando o git falhava (stdout vazio). Não abre caminho novo para furar a fila: quem controla o ambiente da sessão já controlava a cwd. Mutante M1 cobre a troca do `codigo == 0`.
- **stdin.** O código antigo passava `stdin=DEVNULL`; o ponto único não passa `input` e herda o stdin do hook, que `executar` já leu inteiro; `rev-parse --abbrev-ref HEAD` não lê stdin. Sem efeito.
- **Superfície.** `import subprocess` saiu de `hooks/pesado.py`; não sobra chamada de git fora do ponto único no arquivo (`grep subprocess hooks/pesado.py` vazio).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, `git diff`, os 4 testes novos no head e contra a base (sonda de não regressão, não prova de bloqueante), CI do PR. Suíte inteira: só o CI.
