---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-segundo-plano-p1b
commit: 76a95fdce6c4bca94c423cd92e7cbcb099259a00
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 (AGENTE-PRESO-ESPERANDO-SHELL, P1b, PR 1557)

Etapa E1.2497, brief v049-qa-engineer-608, head 76a95fdc, base 32744177. Primeira rodada. Cópia própria do papel, no head da branch; o diff do código testado é só `hooks/segundo_plano.py`, os testes e as duas specs de mutantes.

- ci: 76a95fdce6c4bca94c423cd92e7cbcb099259a00 verde
Run CI do 76a95fdc concluído com sucesso (todas as partes da suíte, instalação 3.14, as duas specs de mutação, teto de pulados, bateria de pareceres e de passos). A catraca do mesmo sha falhou numa execução e passou na seguinte, e está fora da conta; o head atual da branch (63c6c5a7) só soma os pareceres de review e de segurança.

## Achados
- A1 (recomendado) hooks/segundo_plano.py:30 · TERMINO exige cada tag do bloco em uma linha só: notificação com `<summary>` de várias linhas, ou com CRLF, não casa e o shell terminado segue contando, e recusa a entrega. Sondado: sai vazio nos dois casos. Falha segura, mas prende até o P1c; um teste dessa forma antes do P1d.

## Ataque próprio (antes de ler os testes do autor)
Feito direto sobre `TERMINO` e `texto_de_notificacao`, sem os testes do autor:
- Notificação de término de outro shell (id diferente do lançado): não libera, recusa citando só o vivo. Sondado e conferido por teste do autor.
- Duas notificações, uma `running` e outra `completed` para ids distintos: só o id `completed` sai. O bloco `running` seguido de `</task-notification>` não atravessa para o status do bloco seguinte (a tag de fechamento não casa o intermediário).
- Notificação de outro agente: o hook lê só o transcript do próprio agente (`agent-<id>.jsonl`, ou o do agente pedido pelo da sessão), então o término de outro agente não entra; o mesmo id num transcript de outro agente não alcança este. Não há caminho de teste novo a escrever sem tocar a resolução de caminho, que é do P1a.
- Notificação fora de sidechain (`isSidechain` falso ou ausente): ignorada, recusa. Coberto.
- Status fora da lista (`running`, `pending`, vazio, maiúsculas): não termina. Sondado com `running`; id com maiúscula ou mais longo que 9 caracteres não casa.
- Falsificação por texto: bloco dentro de `tool_result`, fala do agente (assistant) e `message` em texto fora dos dois campos não termina. Coberto.
- Residual aceito: dentro de uma mesma notificação do Claude Code, um bloco com dois `<status>` (`running` e depois `completed`) casa. Só o harness escreve o campo de origem; o agente não alcança.
- Residual aceito: texto antes do `<task-notification>` na mesma mensagem também casa. Mesma razão.

## Critério → teste → resultado
O pedido não traz `CA-n` para esta etapa; as obrigações são as guardas do diff (sem teste nascido da estrutura do código).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Shell lançado e terminado (user e attachment) libera calado | Terminado.test_lancado_e_terminado_rc0_passa | forma dos dois campos | passou |
| Cada status de fim termina; `running` não | Terminado.test_cada_status_de_fim, test_status_que_nao_e_fim_recusa | lista de status | passou |
| Só o próprio id termina | Terminado.test_so_o_proprio_id | outro id, dois lançados | passou |
| Notificação juntada em uma linha | Terminado.test_notificacao_juntada | vários blocos | passou |
| Só os dois campos do Claude Code terminam | Terminado.test_so_o_campo_do_claude_code_termina | 15 formas fora do campo (sidechain, origin, tipo, str, quebra de linha) | passou |
| Só sidechain conta para o lançado | Passa.test_so_o_campo_do_claude_code_conta | linha fora de sidechain | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 327441778853614a630ebf1ccdb00d97a6c37bb8 --modulos tests.test_hook_segundo_plano`, rodado por mim, rc=0:
```
vermelho: base=327441778853 head=76a95fdce6c4 módulos=test_hook_segundo_plano (restrito por --modulos)
Terminado.test_cada_status_de_fim · H=ok · B=falha · prova (asserção)
Terminado.test_lancado_e_terminado_rc0_passa · H=ok · B=falha · prova (asserção)
Terminado.test_notificacao_juntada · H=ok · B=falha · prova (asserção)
Terminado.test_so_o_proprio_id · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=26; prova (asserção)=4
```
Os dois testes da classe Terminado que passam na base (o de campos fora do Claude Code e o de `running`) são de recusa: guardam que a nova liberação não vaza, e a prova deles é a mutação abaixo, não o vermelho.

## Mutantes
Cobertura (`bin/forge-mutante --cobertura --base 327441778853614a630ebf1ccdb00d97a6c37bb8`): as linhas 76, 77, 78, 82, 96, 99 e 108 do hook saem `coberta`; nenhuma condição mudada sem mutante. A linha 30 (a regex) tem o mutante do status.

`bin/forge-mutante tests/mutantes/v049-segundo-plano-p1b.json tests/mutantes/v049-segundo-plano-p1b-2.json`, rodado por mim no sha 76a95fdc, 13 mutantes, todos `morreu`:
```
forge-mutante: pedido=v049 rev=76a95fdce6c4 spec=fa8867ed... spec=bd2a639a...
morreu · hooks/segundo_plano.py:96   morreu · hooks/segundo_plano.py:99
morreu · hooks/segundo_plano.py:76 (x3)   morreu · hooks/segundo_plano.py:77
morreu · hooks/segundo_plano.py:78 (x3)   morreu · hooks/segundo_plano.py:82
morreu · hooks/segundo_plano.py:108 (x2)   morreu · hooks/segundo_plano.py:30
```
Sobrevivente: nenhum. Sem mutante equivalente declarado. O CI roda as duas specs e passou.

## Cenários e resultado real
- Suíte inteira: não rodada à mão (PARECER-LE-O-CI); vale o check do CI acima.
- Módulo `tests.test_hook_segundo_plano`: passou em cópia (H=ok em todos os testes, 6,5 s).
- Janela de carga: não é teste de velocidade nem E2E; sem janela exigida. O mutante rodou com load1/nproc 0.00 após uma recusa inicial por carga (a rodada seguinte ficou sem a vez do semáforo, por sandbox).
- E2E e acessibilidade: não se aplicam (hook de linha de comando, sem tela).
