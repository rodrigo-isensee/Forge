---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-pausa-limite
commit: e2c127271745d6705e593d2f698ccb3f8f7010c4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (E1.2189, PR 1490, forge ritmo registra a pausa por limite no quadro)

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Recusa por limite em vigor, uso não medido: cartão PAUSA-LIMITE-<retomada> em Bloqueado, pelo `forge-check movimento`, uma vez por retomada | `PausaPorLimite.test_recusa_registra_o_cartao_em_bloqueado_uma_vez` | 2.ª chamada não duplica; texto da transcrição não chega ao quadro | passou; vermelho na base |
| Recusa fora da forma ou vencida não registra (status diferente de rejected, vencida, além de 7 dias, booleano, texto, enorme, zero, info lista, sem resetsAt) | `test_recusa_fora_da_forma_ou_vencida_nao_registra` | limite de 7 dias, passado, tipos | passou; passa na base por construção (recurso ausente), provado pelos mutantes de `retomada_do_limite` |
| Sessão velha (mais de 5 h), arquivo link e pasta link não são lidos | `test_sessao_velha_ou_link_nao_e_lida` | idade da janela, symlink | passou; mesma observação |
| Uso medido (`limite_conta` presente) não registra | `test_uso_medido_nao_registra` | modo medido | passou; mesma observação |
| Sem quadro ou histórico fifo/link: avisa sem registrar e sem Traceback | `test_sem_quadro_ou_historico_estranho_avisa_sem_registrar` | fifo, link, ausência do KANBAN.md, recusa do movimento | passou; vermelho na base |

## Cenários e resultado real
- Testes do módulo na cópia do head: `python3 -m unittest tests.test_ritmo` · 44 testes, OK (5 novos em `PausaPorLimite`).
- Vermelho: `bin/forge-testes --vermelho 47d59984596a552c1aef438150901967addea320 --modulos test_ritmo` · `vermelho: base=47d59984596a head=02db280f7930 módulos=test_ritmo`; `contagem: não prova (passa na base)=42; prova (asserção)=2`. Os 2 que provam são o de registro e o de aviso sem quadro (`H=ok · B=falha`). Os 3 negativos passam na base porque ela não registra nada; o que os faz falhar está nos mutantes abaixo.
- Mutação: `bin/forge-mutante tests/mutantes/v049-ritmo-pausa-limite.json tests/mutantes/v049-ritmo-pausa-limite-2.json` (1.ª tentativa recusada pela carga; repetida com a máquina folgada: `load1/nproc 0.00`) · `pedido=v049-ritmo-pausa-limite rev=02db280f7930`, 14 mutantes, os 14 `morreu`, nenhum sobrevivente (guardas em `bin/forge-ritmo` linhas 203, 207 duas, 213, 219 duas, 226, 231 três, 237 duas, 242, 269).
- Cobertura: `bin/forge-mutante --cobertura --base 47d59984596a552c1aef438150901967addea320` · `base=47d59984… mb=47d59984… rev=02db280f…`; as 9 condições Python mudadas aparecem `coberta`, nenhuma sem mutante.
- Sondagem à mão (função `retomada_do_limite` com sessão sintética): `resetsAt` NaN, infinito, ±1e300, booleano, nulo, lista, objeto e texto dão `None` sem exceção; inteiro e decimal no futuro dão a hora; bytes inválidos e linhas JSON de outro tipo na mesma sessão não derrubam a leitura. Sem achado.
- Janela de carga: sem `cpu.pressure` no cgroup; `cpu.stat` `usage_usec` 93743521541 no início e 94603311888 no fim (contador acumulado). A primeira rodada de mutantes foi barrada por carga alta (load1/nproc 1.00) e refeita com folga; o veredito dos testes é por asserção, sem depender de tempo.
- Acessibilidade e E2E de navegador: não se aplicam (CLI).
- Casos de abuso de segurança: o parecer de segurança do PR corre em paralelo (4b973b66, sem teste de abuso novo pedido ao QA neste parecer).
- ci: e2c127271745d6705e593d2f698ccb3f8f7010c4 verde

`gh api` dos check-runs do `commit:` (e2c12727): suíte 10/10 success, `bateria (python 3.14)`, `bateria (passos)`, `bateria (verificações longas)`, `catraca (conferência)`, mutação das duas specs e instalação, todos success; `bateria (pareceres)` e `catraca` esperam os pareceres.
- suíte: no CI do PR, 10/10 partes success no `commit:` · rc=0 módulos=test_ritmo
- O que mudou: 1.ª rodada, diff `47d59984..e2c12727` inteiro (bin/forge-ritmo, tests/test_ritmo.py, 2 specs de mutantes, fragmento de changelog). Nenhum teste novo meu; nenhum commit de teste.
