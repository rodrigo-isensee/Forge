---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-teto-jarvis
commit: da126812a1b9fe33884ba7d54000af17341def31
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048, vigia avisa o teto de leituras e comandos do Jarvis (E14.908, 1ª rodada)

PR 1083, base develop e83f6403, head revisado da126812. Diff contra a develop: `hooks/vigia.py` (+39/-1), `tests/test_vigia_teto_jarvis.py` (novo), dois arquivos de mutante e o fragmento de changelog.

- ci: da126812a1b9fe33884ba7d54000af17341def31 verde

## Gatilhos
Gatilhos: hook de controle (`hooks/vigia.py`, evento `Stop`).

## O que foi conferido
- Saída: o aviso `teto-do-turno` (`hooks/vigia.py:415-421`) leva só duas contagens inteiras e texto fixo; nada da transcrição (nome de ferramenta, entrada, resultado) chega ao `detalhe`, ao `violacoes.jsonl` nem ao `systemMessage`. Não usa `additionalContext` e não acrescenta `decision: block` (o Stop não fica preso): coerente com a ADR 0003. Provado em `tests/test_vigia_teto_jarvis.py::test_aviso_ao_dono_sem_bloqueio`.
- Entrada: `uso_do_turno` (`hooks/vigia.py:398-412`) reaproveita as linhas já lidas pelo `entrada-sem-registro` (mesmo deslocamento próprio, sem nova leitura de arquivo); linha inválida, raiz não objeto e `content` não lista são ignorados (teste `test_so_a_chamada_conta_e_nao_o_resultado`). Só bloco `tool_use` conta; `tool_result` com `name` forjado não soma.
- Alcance: só na sessão do Jarvis (`sessao_do_jarvis`, mesma lista de papéis do `conformidade.json`) e só no `Stop` (testes `test_outra_sessao_nao_avisa`, `test_subagent_stop_nao_avisa`). Falsificar o `agent_type` só liga ou desliga um aviso, sem ganho para quem o faz.
- Gravidade 1 (aviso): o resumo continua ordenado pelo mais grave, então o aviso novo não encobre `contorno` nem `versao-sumiu` (`hooks/vigia.py:864`).
- Sonda local: bloco `tool_use` com `name` em forma de lista levanta TypeError em `uso_do_turno`, mas o mesmo registro já o levanta antes em `entradas_sem_registro`/`grava_registro` (`hooks/vigia.py:360`, anterior a este PR) e o `name` é gravado pelo próprio cliente; sem caminho de ataque e fora do delta.
- Teste novo rodado localmente: `python3 -m unittest tests.test_vigia_teto_jarvis`, 8 testes OK. Suíte inteira pelo CI do PR (linha acima).
- Segredos: diff sem credencial nem token.

## Achados

## Sondas

## Detalhe dos achados
Sem achado nesta rodada.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git, `gh pr checks`, execução local do teste novo e sonda em processo. O varredor de segredos dedicado e o SAST não estão no PATH (lacuna registrada).
