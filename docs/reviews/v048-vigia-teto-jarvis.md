---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-teto-jarvis
commit: da126812a1b9fe33884ba7d54000af17341def31
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 E14.906 (E14.831, vigia avisa o teto de leituras e comandos do turno do Jarvis), 1ª rodada do #1083 no da126812

Revisão do diff `e83f6403..da126812`: `hooks/vigia.py`, `tests/test_vigia_teto_jarvis.py`, os dois specs de mutantes e o fragmento do changelog. Fora do diff, li só o que o trecho novo usa: `linhas_novas` (`hooks/vigia.py:139`), `digitado_pelo_dono` e `entradas_sem_registro` (`:322-389`), `sessao_do_jarvis` (`:595`) e o bloco do `Stop` em `verificar` (`:526-536`).

O código faz o que o E14.831 pede. No `Stop` da sessão do Jarvis (`:535`), `teto_do_turno` conta os `tool_use` Read, Grep e Glob como leituras e os Bash como comandos. Acima de 15 em qualquer um dos dois, devolve o aviso `teto-do-turno` com gravidade de aviso (`GRAVIDADE`, `:77`). O texto do aviso traz só contagens, nada da transcrição. Não há `decision`, então o hook não bloqueia (`test_aviso_ao_dono_sem_bloqueio`). O item tem 33 linhas de código mudadas, um comportamento só (H1).

**Turnos abertos por aviso de agente (pedido do brief).** O trecho contado é o que entrou na transcrição desde o `Stop` anterior (`estado["entradas"]`, o mesmo deslocamento do `entrada-sem-registro`). Ele não é recortado pela última fala do dono, então quem abriu o turno não muda a contagem. Rodei uma sonda numa subclasse da fixture, fora da branch. Um turno aberto por `{"type":"user","origin":{"kind":"task-notification"}}` seguido de 16 Read avisa `16 leituras e 0 comandos`. Um turno aberto pela fala do dono seguido de 16 Bash avisa `0 leituras e 16 comandos`. O comportamento está certo no head, mas nenhum teste da branch o prende (A1).

## Achados
- A1 (recomendado) tests/test_vigia_teto_jarvis.py:61 · Turno aberto por aviso de agente (registro user com origin task-notification) conta e avisa no head (sonda), mas nenhum teste o prende; quem recortar o trecho pela fala do dono (texto_do_dono) passa na classe. Acrescente o caso com o aviso de agente abrindo o turno.
- A2 (recomendado) tests/mutantes/v048-vigia-teto-jarvis.json:30 · O M3 troca para `comandos`, nome que não existe: morre por NameError, não pela fronteira. Use `do_bash < TETO_DE_COMANDOS` para que test_no_teto_nao_avisa mate o mutante pelo comportamento.
- A3 (recomendado) hooks/vigia.py:406 · uso_do_turno conta tool_use de registro com isSidechain (sonda: 16 Read de sidechain avisam), e meta.py:298 já os exclui. Sem gatilho visto: o cliente atual grava o subagente em arquivo próprio. Pule o registro com isSidechain, como em meta.py.

## Sondas

## Parecer
Aprovado. Não há bloqueante. O requisito está certo no head, inclusive nos turnos abertos por aviso de agente, e os três achados são recomendados, que viram cartão depois do merge.

- A1: o requisito se cumpre porque o trecho é o deslocamento entre dois `Stop`. A fixture `turno` não grava abertura nenhuma, então a classe não distingue "conta tudo desde o Stop" de "conta desde a fala do dono". Um teste com o registro de aviso de agente abrindo o turno prende o que o brief pediu para conferir.
- A2: o `forge-mutante` marca M3 com "(erro) o teste declarado deu erro sob o mutante". Ele morre por `NameError` em qualquer chamada, não pela fronteira `<=`. O teste `test_no_teto_nao_avisa` mata o mutante válido (15 e 15 com `<` avisaria), então só a declaração precisa de conserto. M5 a M7 também morrem por erro, mas ali o erro é o comportamento que a guarda evita (o `AttributeError` em `[]` ou `{"message": "x"}` derrubaria o hook), e isso vale como prova.
- A3: é coerência com o classificador do `meta.py`, sem defeito provado no cliente atual.

Verificadores: `python3 -m unittest tests.test_vigia_teto_jarvis` deu 8 OK. `bin/forge-mutante --processos 1` com os dois specs matou M1 a M9. `bin/forge-mutante --cobertura --base e83f6403` cobre as 8 linhas de guarda do diff (`:406-411`, `:418`, `:535`). Sem shell no diff. CI no sha revisado: run CI 46556776192 (todos os jobs success, inclusive as 5 partes da suíte) e Catraca 46556776131 success. O head do PR avançou para `0bf62f75`, com os commits só em `docs/qa/` e `docs/security/`.
- ci: da126812a1b9fe33884ba7d54000af17341def31 verde
