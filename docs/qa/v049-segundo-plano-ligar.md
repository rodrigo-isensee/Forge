---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-segundo-plano-ligar
commit: 055acd420e7a27082e274f41f6cb9da457352936
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 (AGENTE-PRESO-ESPERANDO-SHELL, P1d, PR 1613)

Etapa E1.3044, brief v049-qa-engineer-715. Código testado: 055acd42 (head do PR, 2 commits sobre a base 9fc80bf2). Primeira rodada, escopo completo: o diff inteiro. Classe C (controle: liga um hook que barra a entrega do subagente). Sem `CA-n` em `docs/ux`; as obrigações são as da etapa E1.3027 e as do P1b/P1c já testadas em `test_hook_segundo_plano`.

- ci: 055acd420e7a27082e274f41f6cb9da457352936 verde

## Achados
- A1 (recomendado) tests/test_hooks_json_segundo_plano.py:35 · `test_o_script_ligado_existe` passa também na base (o script já existia): não prova a mudança; é guarda de caminho renomeado, não obrigação do P1d. Manter ou fundir ao primeiro teste.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O1: o `hooks.json` liga o `segundo_plano` uma única vez, no PreToolUse, matcher `SubagentHandback`, forma dos vizinhos (`python3 -s -E`, timeout 10) | `test_um_registro_so_no_pretooluse_do_subagenthandback` | um só registro; nenhum outro evento | passou; vermelho na base (asserção) |
| O2: o matcher pega só a entrega (regex inteira contra o nome) | `test_o_matcher_pega_so_a_entrega` | Bash, Agent, SendMessage, Write, Task fora | passou; vermelho na base (exceção: sem registro) |
| O3: o script ligado existe | `test_o_script_ligado_existe` | caminho renomeado | passou; não prova (A1) |
| O4: todo hook do `hooks.json` tem fixture e vice-versa, sem exceção vencida | `test_hooks.test_hooks_json` | igualdade de conjuntos, sem subtração | passou no CI |
| O5: o mapa do `forge-testes` roda os testes de registro quando `hooks.json` ou `segundo_plano.py` mudam | `bin/forge-testes` MAPA (2 linhas) | n/a | conferido no diff |
| O6: a válvula e a falha aberta seguem valendo com o hook ligado | `test_hook_segundo_plano` (39 testes com o módulo novo, rodados por mim) | 3 recusas, 4.ª passa; dúvida libera | passou |

## Cenários e resultado real
**Vermelho antes do verde** (`R-QA`), rodado por mim, árvore limpa, `bin/forge-testes --vermelho 9fc80bf2d5c94a2abbbe8d1143a93349658169c3 --modulos test_hooks_json_segundo_plano` (rc=0):
```
vermelho: base=9fc80bf2d5c9 head=055acd420e7a módulos=test_hooks_json_segundo_plano (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-segundo-plano-ligar.md, hooks/hooks.json, hooks/segundo_plano.py
mantidos no HEAD: tests/test_hooks.py, tests/test_hooks_json_segundo_plano.py
...test_o_matcher_pega_so_a_entrega · H=ok · B=erro · prova (exceção)
...test_o_script_ligado_existe · H=ok · B=ok · não prova (passa na base)
...test_um_registro_so_no_pretooluse_do_subagenthandback · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=1; prova (exceção)=1
rc=0
```
**Rodada local de apoio:** `python3 -m unittest tests.test_hooks_json_segundo_plano tests.test_hook_segundo_plano` deu `Ran 39 tests ... OK`. A suíte inteira é a do CI: no `gh pr checks` do head, as 10 partes da suíte, `catraca`, `mutação (specs do diff)`, `teto de pulados` e `instalação` passaram; só `bateria (espera parecer)` está pendente, o check que este parecer destrava.

**Mutação:** o diff não muda condição de guarda em Python (só JSON, mapa de testes e uma asserção); sem mutante a declarar. A mutação do registro é o vermelho acima (sem o bloco do `hooks.json`, os dois testes de registro caem).

**Janela de carga:** o cgroup deste container não expõe `cpu.pressure`; `cpu.stat` ao fim de uma das rodadas de teste: usage_usec 145701290096, user_usec 98126475664, system_usec 47574814432. Não é E2E nem medição de velocidade.

## Perguntas do brief

**1. Ligar o hook abre caminho para o agente pular a espera?** Não, além do que a válvula prevê de propósito. O hook só lê campos do Claude Code no transcript do agente (`toolUseResult.backgroundTaskId`, `origin.kind`, `is_error`), nunca o texto de saída do shell: o shell não forja bloco de término (`TERMINO` exige linha `user` com `origin.kind == task-notification`; o `<summary>` vem escapado). Saídas do agente, todas previstas: esperar o fim do shell, matá-lo pelo pid (a mensagem manda), ou insistir 3 vezes e passar na 4.ª (válvula, grava `segundo_plano: valvula`). Falha aberta: caminho fora das duas formas, link, arquivo acima de 16 MiB ou leitura acima de 2 s libera e grava `duvida <motivo>`; escolha documentada, não brecha nova. O matcher casa só `SubagentHandback` (O2), então Bash, Agent e SendMessage não são afetados. Fora do que provo aqui: se o Claude Code real dispara o PreToolUse com esse nome e fornece `agent_id` e `transcript_path`. Sem `agent_id` o hook libera (`sem-agente`): o erro dessa suposição vira "não protege", nunca "prende". Ponta a ponta fica com a segurança (E1.3045) e a primeira entrega real.

**2. Ligar o hook abre caminho para ler o que não deve?** Não. Só abre `agent-<aid>.jsonl` do agente do próprio evento: `agent_id` e `session_id` em formato fixo, base `~/.claude/projects` por `realpath`, nome derivado (não o caminho cru), link recusado em qualquer ponto, `O_NOFOLLOW | O_NONBLOCK`, só arquivo regular. Nada do conteúdo é impresso: a recusa cita só ids `b...` de shell (até 5). Registrar o hook não muda isso; muda só o disparo.

**3. A troca de asserção em `tests/test_hooks.py` afrouxa?** Não. Antes: `usados - {_maquina} == fixtures - {segundo_plano}` mais "segundo_plano fora de `usados`" (exceção `FORA_DO_HOOKS_JSON`, que o próprio texto mandava remover ao registrar). Agora: `usados - {_maquina} == fixtures`, sem subtração, mais `assertIn("segundo_plano", usados)`. A igualdade ficou mais estrita (o `segundo_plano` entra nos dois lados: hook sem fixture ou fixture sem registro cai, inclusive ele). O `assertIn` é redundante com ela, mas não enfraquece nada. O resto do teste (`assertIn("Agent|Task", matchers)`) não mudou. Afrouxamento real: nenhum.

## Conferência dos achados recorrentes (PA-7)
Li `docs/engineering/achados-recorrentes.md`: nenhuma classe repete neste diff (sem condição nova, sem lista de nomes, sem texto de fábrica novo). O teste novo compara o registro inteiro e o matcher contra 6 nomes, não só a presença.

## Melhoria vista
Nenhuma nova de fábrica; o `forge-testes --vermelho` já mostra o veredito por teste.
