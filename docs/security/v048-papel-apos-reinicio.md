---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-papel-apos-reinicio
commit: d63cd95a947c2cd7d9aaa874221647e8b42f0d38
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (papel após reinício, PR 1001, 1ª rodada)

E14.280. Diff lido de `develop...d63cd95a`: `hooks/vigia.py` (`lembrar_papel`, `papel_lembrado`, `sessao_do_jarvis`), `hooks/decisao.py` (só docstring), `tests/test_vigia.py` (classe `PapelAposReinicio`), mutantes e fragmento do changelog.

## Gatilhos
Gatilhos: hook do controle (vigia e decisao), estado gravável em `.forge/run/`.

## Detalhe dos achados
Nenhum achado. O que foi conferido:

- **O que o papel destrava.** `sessao_do_jarvis` só decide se saem avisos ao usuário (`systemMessage`) no `Stop`: o "time parado" do vigia (`hooks/vigia.py:740`) e o aviso de decisões (`hooks/decisao.py:36`). Nada bloqueia, nada libera ferramenta, nenhuma guarda do `conformidade` lê o papel. Passar-se pelo Jarvis só faz aparecer aviso, sem ganho para quem forja.
- **O evento prevalece.** `hooks/vigia.py:560`: o `agent_type` do evento vem antes do lembrado; um valor forjado em `papeis.json` não muda o papel de evento que já se identifica (teste `test_agent_type_do_evento_prevalece`; a sonda com `agent_type=forge:dev` e entrada forjada `forge:jarvis` deu `False`).
- **Isolamento por sessão.** A chave é a `session_id` exata do evento (`hooks/vigia.py:563-572`); a entrada de outra sessão não vale para esta (teste `test_startup_do_jarvis_e_compact_sem_agent_type_seguem_jarvis`, a parte de `s2`; a sonda com só `s2` forjada deu `False` para `s1`).
- **Calar o vigia de outra sessão.** Quem grava `papeis.json` e conhece a `session_id` do Jarvis pode trocar o valor dela e calar os avisos dele **depois** de um resume ou compact. Antes deste PR esses eventos já calavam (sem `agent_type`), então o pior caso é a regra de hoje (L28a): não é regressão. No `startup` o `SessionStart` regrava o valor certo.
- **Valor forjado.** Lista, objeto, número, `null`, texto com espaço ou em maiúsculas: todos dão `False` (comparação exata contra `papeis.jarvis` do `conformidade.json`, que vem do plugin, fora do alcance do agente). O gravado é só o `agent_type`, cortado em 100 caracteres (`hooks/vigia.py:586`), e só as últimas 32 sessões.
- **Arquivo plantado.** Link simbólico no lugar de `papeis.json`: o `gravar_json` troca o link pelo arquivo (`os.replace` sobre temporário com `O_NOFOLLOW`), o alvo fica intacto (sonda). A leitura segue o link, mas o conteúdo só entra numa comparação de pertinência. Pasta no lugar: a leitura cala (`OSError`); no `SessionStart`, `lembrar_papel` levanta depois de o `vigia.json` estar gravado e o `executar` registra no erros.log e libera (hook só de aviso). JSON aninhado demais levanta `RecursionError`, que `papel_lembrado` não pega; cai no `except Exception` do `aviso_time_parado` e do `executar`: falha aberta num hook só de aviso, sem ganho para quem planta.
- **Concorrência.** `lembrar_papel` roda sob a `hook.trava()` do `iniciar` (`hooks/vigia.py:422-435`): sem perda de atualização entre dois `SessionStart`.

Sem caminho de ataque com ganho: nenhum achado bloqueante ou recomendado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Residual registrado acima (calar os avisos do Jarvis após resume com `papeis.json` forjado), igual ao comportamento anterior ao PR.

Provas: os 8 testes de `PapelAposReinicio` rodados localmente no head (OK); sondas próprias com valores forjados, link, pasta e JSON aninhado. CI do head `d63cd95a`: run 46247310450 do PR 1001, conclusão success (as 5 partes da suíte, bateria, instalação e catraca verdes). Ferramentas de varredura de segredos e de SAST: ausentes do PATH (lacuna; o diff não traz segredo nem configuração).
