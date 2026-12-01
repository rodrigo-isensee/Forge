---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-status-agentes
commit: 6187b416de4f01f69d81d61e0fb004c358838b9d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (forge-status --agentes, E14.832), volta 1 (E14.920)

Gatilhos: leitura do registro de controle do R-TETO (`agentes.json` do hook `agentes`) e exibição no terminal do dono de texto gravado a partir do evento do agente.

Revalidação por delta: `forge-check parecer delta` em `62663330..6187b416`. Do domínio, só `bin/forge-status` (`agentes_do_registro`); fora dele, `tests/test_forge_status.py` e a spec de mutante `-2`. A 1ª rodada (c85cab08) fica no git.

Delta lido: a montagem das linhas entrou no `try` (`bin/forge-status:173-193`) e o vivo cujo `desde` não é número finito levanta `EstadoIlegivel` pelo mesmo `caiu_em_finito` do hook (`hooks/agentes.py:668`, que trata o inteiro enorme como não finito). O id não hasheável cai no `TypeError` já capturado. Sondas locais (biblioteca padrão, registro num projeto temporário, `--agentes --raiz`), todas com saída 0 e sem traceback: no vivo, `desde` 1e999, 10**400 e -10**400 e id lista ou objeto dão `registro ilegível`; `-Infinity`, `NaN` e `true` ficam fora pelo prazo (`0 vivos`); tipo lista e descrição objeto saem como texto; OSC, BEL e CSI de 8 bits na descrição viram espaço; autor com `desde` 1e999 dá `registro ilegível`. O teste novo cobre os três casos do A1.

## Achados
- A1 (recomendado) bin/forge-status:176 · corrigido em 6187b416: `desde` não finito ou inteiro enorme num vivo e `id` não hasheável viram `registro ilegível` com saída 0; sondas locais e teste novo.
- A2 (recomendado) bin/forge-status:53 · não explorável: `sem_controle` não tira formatação bidirecional (U+202E passa); a saída é só informativa e não decide nada. Aberto e sem mudança no delta.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. A suíte inteira vale pelo CI do head (run 46561013486, `headSha` 6187b416, success: suíte 1 a 5, bateria, catraca, instalação e teto de pulados verdes). Varredor de segredo e SAST não estão no PATH: lacuna, sem instalação. O delta não toca workflow, dependência nem segredo.

- ci: 6187b416de4f01f69d81d61e0fb004c358838b9d verde
