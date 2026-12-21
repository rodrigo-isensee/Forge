---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-abertura-registro
commit: 68b51bd8d7e3c521269dfb37094b94ec6b7f7cc4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049 (PR 1640, PR-1a do registro `abertura`)

Etapa E1.3224. Diff lido: `develop` 7c1ae84 até 68b51bd8d (`hooks/doutor.py`, `tests/test_doutor.py`, `tests/test_sandbox_controle.py`, dois arquivos de mutantes, fragmento do changelog). Ataques de referência: V1.2 e V1.3 da lista v2 (`docs/security/ameacas/v049-versao-patch-v2.md`, E1.3168), só as linhas cujo dono é o PR-1a.

Gatilhos: hook de controle do Forge, estado em `.forge/run/` que uma guarda futura (PR-1e) vai ler.

CI do head 68b51bd8d (run 50882488401): todos os checks concluídos e verdes, fora `bateria (espera parecer)`, que espera este parecer. Rodados aqui: `RegistroDeAbertura`, `AberturaPeloHook` e `ControleVazio` (19 testes, OK).

Mitigações do PR-1a, com evidência e teste:
- V1.2b (gravação): só por `gravar_json`, `hooks/doutor.py:369`; leitura do Stop com `O_NOFOLLOW`, `O_NONBLOCK` e teto de 4 KiB, `hooks/doutor.py:347-356`. Teste `tests/test_doutor.py:1625` (link não seguido ao ler nem ao gravar) e `:1638` (fora da forma, maior que 4 KiB, `null`, vazio).
- V1.2c: registro sempre novo, `ultima_vista` null sem versão no cache, `hooks/doutor.py:365-369`. Teste `tests/test_doutor.py:1558` e `tests/test_sandbox_controle.py:258-267`.
- V1.2d: ler e gravar sob `hook.trava()` nos dois eventos, e o Stop confere `em` e `versao` antes de gravar, `hooks/doutor.py:382-394`. Testes `tests/test_doutor.py:1591`, `:1602`, `:1612`.
- V1.2e (b): só em parte, ver A1. Teste `tests/test_doutor.py:1645` cobre a falha dentro da trava.
- V1.3a e V1.3d (lado do gravador): `agora_utc` lê o relógio do sistema em UTC, sem variável de ambiente, `hooks/doutor.py:49-51`. Teste `tests/test_doutor.py:1572` (`FORGE_HOJE` de pé não muda `em` nem `atras_desde`).
- V1.3b: `atras_desde` gravado uma vez só, `hooks/doutor.py:384-385`. Teste `tests/test_doutor.py:1564`.
- V1.3e: todo `source` regrava, pelo hook de verdade em modo isolado. Teste `tests/test_doutor.py:1661`.

Fora do PR-1a (continuam com o PR-1e e com o D1): V1.2a, a leitura estrita de V1.2b, V1.2e (a), V1.2f, V1.3a e V1.3c do lado do leitor. Hoje ninguém lê o registro, então o diff não abre caminho de ataque novo.

## Achados
- A1 (recomendado) hooks/doutor.py:365 · V1.2e-b só vale com a trava aberta: se `hook.trava()` falha (`.trava` virou pasta), sai OSError antes do try interno, o `abertura` velho fica e vale pela sessão nova. Apagar `abertura` também quando a trava falha, com teste.

## Sondas

## Detalhe dos achados
**A1.** Evidência: `hooks/doutor.py:365` (o `with hook.trava()` fica fora do `try` que apaga o registro em `:370-374`) e `hooks/doutor.py:420-423` (quem chama só registra o erro). Sonda executada (interpretador em modo isolado, scratchpad da sessão): `.trava` criada como pasta, `abertura` antigo com `em` de 2026-12-01, `gravar_abertura` sob o `try` de `principal`. Esperado: registro apagado. Obtido: `IsADirectoryError` no erros.log e o `abertura` de 2026-12-01 continua no disco. Caminho de ataque: com o D1 entregue, o agente no sandbox não grava `abertura` nem `versao-nova`, mas `.forge/run/.trava` não está no `denyWrite` (`templates/projeto/.claude/settings.json:39-43` lista `.forge/config.json`, `.forge/run/agentes.json`, `.forge/run/pesado.json` e `~/.forge/maquina`). Trocar `.trava` por uma pasta faz a sessão nova herdar a `ultima_vista` antiga, e o PR-1e daria a tolerância de V1.3 a uma sessão que já abriu atrasada. O ganho tem limite de 2 dias (prazo de V1.3), que a lista aceitou para o registro velho, mas a mitigação V1.2e (b) diz "se a regravação falhar", e a trava faz parte dela. Hoje não há leitor: a exploração depende do PR-1e. Severidade: baixa. Correção mínima: em `gravar_abertura`, tentar o `os.unlink(hook.run() / "abertura")` (com `contextlib.suppress(OSError)`) também quando a entrada em `hook.trava()` falhar, e registrar o erro; teste com uma trava fingida que levanta OSError. Esforço: P. Dono: o autor do PR 1640 (etapa E1.3211).

## Riscos aceitos e ferramentas
Nenhum risco aceito neste parecer. Ferramentas: leitura estática, a sonda acima e os testes novos. O varredor de segredos e o SAST não estão no PATH desta estação: lacuna registrada. O diff não traz credencial nem dado pessoal (busca por palavra-chave, nenhum resultado).
