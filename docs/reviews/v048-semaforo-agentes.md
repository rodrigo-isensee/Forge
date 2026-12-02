---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-agentes
commit: 8aa3f0a7db3d2b3c6b36caac13841440ec0f4b8c
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (E14.1452), O7-SEMAFORO-PESADO no forge-testes e no forge-mutante, PR 1143

Primeira rodada, o PR inteiro (base 7b9a4b06..8aa3f0a7, 9 commits). Na 1.ª gravação o CI ainda não tinha rodado neste head; depois rodou (run 46949700011, todos os jobs concluídos e verdes).

- ci: 8aa3f0a7db3d2b3c6b36caac13841440ec0f4b8c verde
- delta lido (`forge-check parecer delta`, 8aa3f0a7..1d5fe9f6): nenhum arquivo do domínio mudou; A1 segue.

- testes do item: `python3 -m unittest tests.test_semaforo_rodada` na cópia do head: 10 testes, OK (4,5 s).
- mutantes declarados: `bin/forge-mutante tests/mutantes/v048-semaforo-agentes.json`: SR-M1 a SR-M10 morreram.
- cobertura das guardas: `bin/forge-mutante --cobertura --base 7b9a4b06`: as 6 guardas do diff cobertas; `hooks/pesado.py:481` isenta com motivo.
- segurança: parecer aprovado em `docs/security/v048-semaforo-agentes.md` (79d267e6); citado, não refeito.
- tamanho (H1): cerca de 60 linhas de código (16 no forge-mutante, 19 mais 5 do mapa no forge-testes, 20 no hook), um comportamento.

## Achados
- A1 (bloqueante) hooks/pesado.py:494 · Com a pasta da máquina gravável (sessão sem sandbox), o PreToolUse de `bin/forge-mutante` ou `bin/forge-testes` (PELOS_ARGUMENTOS) pega a vez com o pid da sessão; o `--rodada` do filho tem outro pid, vê a vez como de outra sessão e espera o teto inteiro (240 s) por si mesmo (S1).
- A2 (recomendado) bin/forge-mutante:1233 · O hook roda com `cwd=raiz` (a pasta do script), não a do chamador: num projeto, o forge-mutante do PATH vem do cache do plugin, sem git, e a vez nunca é pedida (S2); o fragmento promete a rodada de agente sem dizer que vale só no clone do Forge.
- A3 (recomendado) bin/forge-testes:1322 · `esperar_a_vez` é cópia literal da de `bin/forge-mutante:1224`; o módulo comum que os dois carregam (`bin/forge_apoio_testes.py`) é o lugar dela, com um teste só.
- A4 (recomendado) hooks/pesado.py:490 · O evento finge `.githooks/pre-push --suite`: a vez gravada e o aviso de espera de quem vem atrás mostram esse comando, não o forge-mutante ou forge-testes que a pediu; passe o comando real (forma pesada) no evento.

## Sondas
- S1 · clone de brinquedo, máquina gravável, FORGE_PESADO_ESPERA_S=8: PreToolUse de `bin/forge-mutante x.json` pelo processo W, depois `pesado.py --rodada` num filho de W · espera: sai sem esperar · obtido: esperou 8,7 s, aviso "tarefa pesada de outra sessão"; sem o PreToolUse, 0,2 s
- S2 · cópia de bin, hooks e .claude-plugin numa pasta sem git, `python3 -I <cópia>/bin/forge-mutante spec.json` num projeto git com FORGE_MAQUINA gravável · espera: vez gravada em maquina/pesado.json · obtido: M1 morreu e nenhum pesado.json criado

## Parecer
Reprovado por A1. O desenho é pequeno e bem posto: pede a vez antes da rodada, nunca falha (teto pelo `timeout`, erro pego), pula sob o envio, com symlink ou hook ausente e no sandbox, e cada guarda tem mutante morto e teste do ramo de falha. Mas o `--rodada` não reconhece a vez que o PreToolUse do mesmo comando já pegou: o caso é justamente o comando que o hook já trata como pesado (`bin/forge-mutante`, `bin/forge-testes`), e fora do sandbox cada rodada perde 4 min esperando a si mesma. Hoje o sandbox esconde o defeito porque a pasta da máquina é só leitura lá; ele aparece na sessão sem sandbox ou se essa pasta for liberada.

Correção mínima sugerida: no `--rodada`, a vez cujo pid é ancestral do processo que chamou (a sessão que lançou o comando) conta como desta sessão e o hook sai sem esperar; teste com o PreToolUse antes do `--rodada`, como a S1, e mutante dessa guarda. A2 a A4 não bloqueiam e viram cartão depois do merge.
