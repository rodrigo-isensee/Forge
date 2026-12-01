---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-status-agentes
commit: 626633305b85229e24a94cea046c14f40d5d568f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (forge-status --agentes, E14.832), 1ª rodada (E14.899)

Gatilhos: leitura do registro de controle do R-TETO (`agentes.json` do hook `agentes`) e exibição no terminal do dono de texto gravado a partir do evento do agente (descrição, tipo, branches).

PR 1081, diff `e83f6403...62663330`: `bin/forge-status` (opção `--agentes`), `tests/test_forge_status.py`, duas specs de mutante e o fragmento de changelog. Só leitura: a opção não grava o registro nem decide nada; reaproveita `ler_estado` (sem seguir link, sem esperar FIFO, com teto de tamanho e de aninhamento) e os filtros `vigentes`, `autores_vigentes` e `lapides_vigentes` do hook. Caractere de controle C0, DEL e C1 de qualquer campo vira espaço (`sem_controle`, `bin/forge-status:191`), conferido por sonda com OSC, CSI e C1 em id, tipo, descrição e branch de vivo e de autor parado; linha cortada em 300.

## Achados
- A1 (recomendado) bin/forge-status:184 · o contrato diz que registro ilegível vira uma linha `agentes:` e sai com 0, mas `desde` 1e999 ou inteiro enorme num vivo e `id` lista quebram fora do `try` (ValueError do NaN, OverflowError, TypeError não hasheável): traceback e saída 1.
- A2 (recomendado) bin/forge-status:191 · não explorável: `sem_controle` não tira formatação bidirecional (U+202E passa), que pode reordenar a descrição na linha do dono; a saída é só informativa e não decide nada.

## Sondas

## Detalhe dos achados
A1. Evidência: `bin/forge-status:181` (`{a.get("id") ...}` com id lista), `:184` (ordenação por `desde`) e `:161-162` (`int(... // 60)` com `agora - inf`), todos depois do `try` de `:173-180`. Sondas locais (registro gravado num projeto temporário, `--agentes --raiz`): `{"agentes":[{"id":"x","desde":1e999}]}` dá `ValueError: cannot convert float NaN to integer`, saída 1; `desde` 10**400 dá `OverflowError`, saída 1; `{"id":["l"], ...}` dá `TypeError: unhashable type: 'list'`, saída 1. A lápide com `desde` infinito já sai certa (`registro ilegível`), porque `lapides_vigentes` levanta `EstadoIlegivel`. Caminho de ataque: quem já escreve no `.forge/run/` do dono (ou um defeito do hook) derruba a visão dos agentes; sem ganho além de esconder a lista, por isso recomendado. Severidade: baixa. Correção mínima: montar as linhas dentro do `try` e acrescentar `OverflowError` à captura (ou ignorar o vivo cujo `desde` não é finito e cujo id não é texto nem nulo), com teste para os três casos. Esforço P. Dono: autor da branch.

A2. Evidência: `bin/forge-status:53` (classe `[\x00-\x1f\x7f-\x9f]`) aplicada em `:191`; sonda com `a<U+202E>b` na descrição sai com o U+202E intacto. Severidade: informativa. Correção mínima, se quiser: trocar também a categoria Unicode `Cf` por espaço em `sem_controle`. Esforço P. Dono: autor da branch.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. A suíte inteira vale pelo CI do head (`gh pr checks 1081`: suíte 1 a 5, bateria, catraca, instalação e teto de pulados verdes). Rodei só as sondas acima, com a biblioteca padrão. Ferramentas ausentes no PATH, registradas como lacuna e não instaladas: varredor de segredo e SAST. O diff não toca workflow, dependência nem segredo.

- ci: 626633305b85229e24a94cea046c14f40d5d568f verde
