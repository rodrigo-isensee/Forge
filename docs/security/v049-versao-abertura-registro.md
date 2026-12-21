---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-abertura-registro
commit: 710a2f1e0a0dabf337769772b185364554b8c297
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049 (PR 1640, PR-1a do registro `abertura`), revalidação

Etapa E1.3224, volta por delta. A rodada anterior (head 68b51bd8d) fica no git. Delta lido por `forge-check parecer delta`: 68b51bd8d..710a2f1e0. No domínio, só `hooks/doutor.py` (`gravar_abertura` e a função nova `descartar_abertura`). Fora do domínio: `tests/test_doutor.py` e os três arquivos de mutantes. Os testes novos foram lidos porque provam o A1.

Gatilhos: hook de controle do Forge, estado em `.forge/run/` que uma guarda futura (PR-1e) vai ler.

CI do head 710a2f1e0 (run 50892501238): todos os checks concluídos e verdes. Rodados aqui: `RegistroDeAbertura` e `AberturaPeloHook` (14 testes, OK).

Achados anteriores:
- A1 (recomendado): corrigido. A entrada em `hook.trava()` agora fica dentro do `try` externo, `hooks/doutor.py:365-375`, e `descartar_abertura` (`:378-382`) registra o erro e apaga o registro velho. Refiz a sonda do A1 pelo teste `tests/test_doutor.py:1680`: `.trava` como pasta, registro de 2026-12-01 no disco, SessionStart pelo hook de verdade. Esperado e obtido: registro apagado, `IsADirectoryError` no erros.log, rc 0.

O que mais o delta muda: `descartar_abertura` engole só o OSError do `unlink`, e o erro de origem continua indo ao erros.log. Nenhuma exceção nova sobe ao `principal`.

## Achados
- A2 (recomendado) hooks/doutor.py:366 · V1.2e-b: a trava que trava (não falha) deixa o registro velho. Com `.trava` virando FIFO, ou com o flock preso por outro processo, o SessionStart estoura os 10 s do hooks.json e o `abertura` antigo fica. Apagar o registro antes de pedir a trava, com teste.

## Sondas

## Detalhe dos achados
**A2.** Evidência: `hooks/doutor.py:366` (`with hook.trava()`), `hooks/_comum.py:2783-2791` (o `open(..., "a")` e o `flock(LOCK_EX)` bloqueiam sem prazo), e o `timeout: 10` do doutor em `hooks/hooks.json:292` e `:353`. O doutor chama `executar` sem vigia de prazo. Sonda executada (interpretador em modo isolado, scratchpad da sessão, mesmo arranjo do teste de `tests/test_doutor.py:1680`, processo morto aos 10 s como faz o harness): (1) `.trava` criada como FIFO: o hook estoura o prazo e o `abertura` de 2026-12-01 continua no disco; (2) `.trava` comum com `flock` exclusivo preso por outro processo: mesmo resultado.

Caminho de ataque: é o mesmo do A1. Com o D1, o agente no sandbox não grava `abertura`, mas pode gravar em `.forge/run/.trava`, e um `flock` preso em segundo plano nem precisa trocar o arquivo. A sessão nova herda a `ultima_vista` antiga, e o PR-1e daria a tolerância de V1.3 a uma sessão que já abriu atrasada. O ganho tem teto de 2 dias, e hoje não há leitor.

Severidade: baixa. É explorável do mesmo jeito que o A1, então não cabe `não explorável:`.

Correção mínima: em `gravar_abertura`, antes do `with hook.trava()`, fazer `os.unlink(hook.run() / "abertura")` sob `contextlib.suppress(FileNotFoundError)` e mandar outro OSError a `descartar_abertura`. Assim, travar, falhar ou morrer por prazo nunca deixa o registro velho. O Stop já trata o registro ausente sem gravar (`tests/test_doutor.py`, caso apagado no meio). Teste: `.trava` como FIFO ou flock preso por um processo filho, SessionStart com prazo curto no teste, e conferir que o `abertura` velho sumiu.

Esforço: P. Dono: o autor do PR 1640 (etapa E1.3211).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do delta, a sonda acima e os testes do delta. O varredor de segredos e o SAST não estão no PATH desta estação: lacuna registrada. O delta não traz credencial nem dado pessoal.
