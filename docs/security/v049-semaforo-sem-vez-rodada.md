---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-sem-vez-rodada
commit: 245b4274e3dd5ae6a607b07fb9d20ce8853dab32
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (semáforo PR-2, o `--rodada` vencido sem a vez sai 4, E1.3304)

Diff `b673bde27..245b4274e` (PR 1654): `hooks/pesado.py` (saída `SAIDA_SEM_VEZ` no `--rodada` vencido, `SAIDA_SANDBOX` no sandbox, constantes de `bin/forge_semaforo.py` carregado só no `--rodada`), o mapa de `bin/forge-testes`, testes e specs de mutante. Ataques do desenho lidos em `docs/kanban/desenho-semaforo-unico.md` §5 (pasta de controle). O commit seguinte no remoto (`33c23d5b3`) é só o parecer de review.

## Gatilhos
Gatilhos: controles-do-forge (hook `pesado`, contrato de saída lido por `bin/forge_semaforo.py`).

## Achados
- A1 (recomendado) hooks/pesado.py:548 · não explorável: só com `bin/forge_semaforo.py` de outra árvore, sem `SAIDA_SEM_VEZ`. O atributo ausente vira exceção dentro do `executar`, que sai 0 e o cliente lê "pega" (S6b). Conferir os três atributos em `contrato_da_rodada` (falha na carga, rc 1).

## Sondas

## Detalhe dos achados
Ataques do desenho (§5), com a prova:
- (a) `FORGE_ENTRADA=push` dispensa a vez (`bin/forge_semaforo.py:35`): **não vira cartão de segurança.** Pela chamada Bash do agente, o PreToolUse segue barrando: o classificador marca como pesado `FORGE_ENTRADA=push bin/forge-mutante`, `env FORGE_ENTRADA=push ...`, `export ...; bin/forge-mutante` e `bash -c "..."` (sonda-a, os quatro `True`). Fora dela (script lançado por outro processo), quem define a variável já executa código com o mesmo usuário e pode rodar os testes sem o `forge-mutante`: não há fronteira cruzada nem ganho além do que já tem. Fica como governança de carga, sem caminho de ataque (proporcionalidade).
- (b) Hook e cliente de versões diferentes: o cliente lê `pega` só com `SAIDA_VEZ` (`bin/forge_semaforo.py:43`); qualquer outro rc é `sem_vez`. Hook novo com cliente antigo: 4 vira `sem_vez`. Hook antigo com cliente novo: o rc 0 do vencido segue (o defeito que este PR fecha). Hook novo com o módulo ausente: rc 1, `sem_vez` (S1). Única brecha: módulo presente sem a constante (A1).
- (c) Cliente de `bin/` que lê 4 como 0: nenhum. `forge-mutante` (`pedir_a_vez`) e `forge-testes` (`pedir_a_vez`) passam pelo módulo. O `.githooks/pre-push:659` roda o hook no modo PreToolUse (sem `--rodada`) e não lê o rc. O `test_so_o_modulo_chama_o_rodada` guarda isso.
- (d) Recusa por carga em laço: não há repetição. O `forge-mutante` chama `pedir_a_vez` uma vez (`bin/forge-mutante:2013`) e, acima do teto, sai 2 sem rodar (C4, `test_fila_cheia_mutante_acima_do_teto_recusa`). O `forge-testes` só avisa e segue.
- (e) O sandbox sai 4: não. O desvio do sandbox (`hooks/pesado.py:591`) vem antes do `executar` e sai `SAIDA_SANDBOX` (S4, rc 3; `test_sandbox_sai_saida_sandbox_e_nao_sem_vez`).

Itens pedidos:
- Módulo envenenado: o hook carrega o arquivo pelo caminho absoluto da pasta real dele (`hooks/pesado.py:577`, `Path(__file__).resolve()`), sem `sys.path`, e o cliente o chama com `-s -E` e o cwd na pasta da rodada. S2: o veneno em `<pasta>/forge_semaforo.py`, `<pasta>/bin/`, `<pasta>/hooks/` e no `PYTHONPATH` não é carregado (rc 0, marcador ausente). Quem grava em `bin/` do plugin já grava no próprio hook: não há vetor novo.
- Saída 1 sem o módulo: vira `sem_vez` em todos os clientes (S1: `Vez(estado='sem_vez', causa='saiu 1')`). Módulo com erro de sintaxe: rc 1 (S5). O PreToolUse comum não carrega o módulo e segue com rc 0 sem ele (S3).

Sondas (scratch da sessão, plugin e pasta sintéticos, nada fora dele): S1 sem módulo `rc=1`, cliente `sem_vez`; S2 veneno `rc=0, envenenado=False`; S3 PreToolUse sem módulo `rc=0`; S4 sandbox `rc=3`; S5 módulo quebrado `rc=1`; S6b dona viva na vez, prazo 1 s: módulo íntegro `rc=4` com o aviso R-TETO, módulo sem `SAIDA_SEM_VEZ` `rc=0` e `AttributeError` no `erros.log`. Nenhuma prova bloqueante, por isso o bloco `## Sondas` fica vazio.

A1 · caminho de ataque: nenhum realista (a árvore do plugin é a raiz de confiança, e hook e módulo saem juntos desde o PR-1). Severidade baixa. Correção mínima: em `contrato_da_rodada`, recusar o módulo sem `SAIDA_VEZ`, `SAIDA_SANDBOX` e `SAIDA_SEM_VEZ` (exceção fora do `executar`, rc 1). Esforço P. Dono: autor do PR.

Cartão (fora do delta, já existia antes do PR; `R-REVIEW` G1.2), ao dono de `hooks/pesado.py`: no `--rodada`, qualquer erro interno em `principal` cai no `except Exception` de `hooks/_comum.py:3124` e sai 0 (`:3125`, ADR 0003: erro interno libera). O cliente lê 0 como "pega". Na sonda S6 com o plugin sem `bin/forge-check`, a dona e o pedinte saíram com rc 0, ou seja, dois "pega" ao mesmo tempo (quebra o C1). Sem atacante, a falha é de exclusão: uma rodada pesada começa sem a vez e sem saber disso, que é o critério de parada do desenho. Correção mínima: no `--rodada`, o erro interno sai com rc diferente de `SAIDA_VEZ` (o PreToolUse segue como está). Aperta, não afrouxa. Severidade baixa, esforço P.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: o PR não toca workflow, dependência nem segredo; `gitleaks`, `actionlint` e `zizmor` não foram necessários. Suíte: só no CI do PR 1654. Rodados localmente: `tests.test_semaforo_carga`, `tests.test_forge_semaforo` e `tests.test_semaforo_rodada` (29 testes, OK).
