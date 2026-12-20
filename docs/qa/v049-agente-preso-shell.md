---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-agente-preso-shell
commit: 657f0f7dfdfa353c26f1c57b888a65806570aa2b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049 agente preso esperando shell (E1.2978, válvula P1c)

- ci: 657f0f7dfdfa353c26f1c57b888a65806570aa2b verde

`gh pr checks 1601`: todos os checks verdes no head, fora `bateria (espera parecer)` (espera este parecer). Inclui as 10 partes da suíte e `mutação (specs do diff)` das duas specs.

## Achados

## Critério → teste → resultado
Sem especificação de UX; as obrigações vêm do cartão AGENTE-PRESO-ESPERANDO-SHELL (P1c) e do brief.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 3 recusas com shell vivo: a 4ª chamada passa e grava `valvula 3 <id>` | Valvula.test_tres_recusas_passam_e_marcam | máximo (3) | passou |
| 2 recusas ainda recusam; linhas sem bloco não derrubam a leitura | Valvula.test_duas_recusas_ainda_recusam | logo abaixo do limite | passou |
| o texto do erro não decide (A13) | Valvula.test_envoltorio_qualquer | n/a | passou |
| a entrega aceita zera a rodada (A14) | Valvula.test_rodada_zera_na_entrega_aceita | is_error ausente ou falso | passou |
| só o erro de SubagentHandback do próprio agente conta (A3) | Valvula.test_so_o_erro_da_entrega_conta | outra ferramenta, papel, tipo, is_error texto, fora de sidechain | passou |
| sem shell vivo, sem marca nem recusa | Valvula.test_sem_shell_vivo_nao_marca | shell terminado | passou |
| recusa legítima fora da válvula segue valendo | Recusa, Terminado, Caminho (módulo inteiro, 36 testes) | duas formas de caminho, dúvida, teto | passou |

## Cenários e resultado real
- Módulo: `python3 -m unittest tests.test_hook_segundo_plano` em 657f0f7d: Ran 36 tests, OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho 9808fb466b --modulos test_hook_segundo_plano`: `contagem: não prova (passa na base)=34; prova (asserção)=2`. Os 2 que provam: `test_tres_recusas_passam_e_marcam` e `test_envoltorio_qualquer`. Os outros testes da classe Valvula são negativos (guardam que nada mude fora da válvula) e passam na base de propósito; a morte deles sob mutante é a prova.
- Mutação: `bin/forge-mutante --cobertura --base 9808fb466b`: toda condição mudada tem mutante declarado (SPC3, 4, 5, 6, 8, 9, 11, 12), sem linha descoberta. A rodada local dos mutantes não executou (`semáforo da máquina saiu 3`, carga 1.00 acima do teto 0.75, duas tentativas); vale o check do CI `mutação (specs do diff)` verde no head para `v049-agente-preso-shell.json` e `-2.json`. Mutantes locais: não rodados.
- Recusa legítima fora da válvula: a válvula só age com `vivos` e `recusas >= 3`; sem shell vivo vale o P1b, e a dúvida continua liberando com a marca `duvida`. A guarda `if vivos:` fica depois da válvula, intacta.
- Contagem forjável pelo agente: o hook lê só `tool_use` `SubagentHandback` e `tool_result` com `is_error is True` ligado por `tool_use_id`, em linha de sidechain; o texto do erro nunca é lido. O agente só aumenta a contagem chamando `SubagentHandback`, e cada chamada com shell vivo já é recusada pelo hook: o limite é o desenho (3 recusas e passa), sem caminho que abra antes. Resíduo: recusa de outro hook na mesma ferramenta também soma (A13, decisão do desenho); não abre outra guarda, só esta.
- Afrouxamento real: não. A válvula é o desenho aprovado do P1c e o hook segue fora do hooks.json (inerte até o P1d).
- Acessibilidade e E2E: não se aplicam (hook de CLI, sem tela).
