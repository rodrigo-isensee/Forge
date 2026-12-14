---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-pausa-limite
commit: b860dd3504e8c53ce16a8f957ecbedc79991140e
parecer: aprovado
escopo: incremental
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
| Sessão `*.jsonl` que é fifo não trava o forge ritmo (A1 da segurança): ignorada, o arquivo regular ao lado é lido | `AvisoLimiteConta.test_sessao_fifo_e_ignorada`, `PausaPorLimite.test_sessao_fifo_e_ignorada` | arquivo que não é regular (fifo) | passou; vermelho na base (erro) |

## Cenários e resultado real
- Testes do módulo na cópia do head: `python3 -m unittest tests.test_ritmo` · 44 testes, OK (5 novos em `PausaPorLimite`).
- Vermelho: `bin/forge-testes --vermelho 47d59984596a552c1aef438150901967addea320 --modulos test_ritmo` · `vermelho: base=47d59984596a head=02db280f7930 módulos=test_ritmo`; `contagem: não prova (passa na base)=42; prova (asserção)=2`. Os 2 que provam são o de registro e o de aviso sem quadro (`H=ok · B=falha`). Os 3 negativos passam na base porque ela não registra nada; o que os faz falhar está nos mutantes abaixo.
- Mutação: `bin/forge-mutante tests/mutantes/v049-ritmo-pausa-limite.json tests/mutantes/v049-ritmo-pausa-limite-2.json` (1.ª tentativa recusada pela carga; repetida com a máquina folgada: `load1/nproc 0.00`) · `pedido=v049-ritmo-pausa-limite rev=02db280f7930`, 14 mutantes, os 14 `morreu`, nenhum sobrevivente (guardas em `bin/forge-ritmo` linhas 203, 207 duas, 213, 219 duas, 226, 231 três, 237 duas, 242, 269).
- Cobertura: `bin/forge-mutante --cobertura --base 47d59984596a552c1aef438150901967addea320` · `base=47d59984… mb=47d59984… rev=02db280f…`; as 9 condições Python mudadas aparecem `coberta`, nenhuma sem mutante.
- Sondagem à mão (função `retomada_do_limite` com sessão sintética): `resetsAt` NaN, infinito, ±1e300, booleano, nulo, lista, objeto e texto dão `None` sem exceção; inteiro e decimal no futuro dão a hora; bytes inválidos e linhas JSON de outro tipo na mesma sessão não derrubam a leitura. Sem achado.
- Janela de carga: sem `cpu.pressure` no cgroup; `cpu.stat` `usage_usec` 93743521541 no início e 94603311888 no fim (contador acumulado). A primeira rodada de mutantes foi barrada por carga alta (load1/nproc 1.00) e refeita com folga; o veredito dos testes é por asserção, sem depender de tempo.
- Acessibilidade e E2E de navegador: não se aplicam (CLI).
- Casos de abuso de segurança: o parecer de segurança do PR corre em paralelo (4b973b66, sem teste de abuso novo pedido ao QA neste parecer).
- CI da 1.ª rodada (head e2c127271745d6705e593d2f698ccb3f8f7010c4): verde

`gh api` dos check-runs do `commit:` (e2c12727): suíte 10/10 success, `bateria (python 3.14)`, `bateria (passos)`, `bateria (verificações longas)`, `catraca (conferência)`, mutação das duas specs e instalação, todos success; `bateria (pareceres)` e `catraca` esperam os pareceres.
- suíte: no CI do PR, 10/10 partes success no `commit:` · rc=0 módulos=test_ritmo
- O que mudou: 1.ª rodada, diff `47d59984..e2c12727` inteiro (bin/forge-ritmo, tests/test_ritmo.py, 2 specs de mutantes, fragmento de changelog). Nenhum teste novo meu; nenhum commit de teste.

## Revalidação da volta 1 (E1.2206, head b860dd35, delta f6357a02..b860dd35)
- O que mudou (`1ed676a7` correção e `b860dd35` testes): `bin/forge-ritmo` troca `is_symlink()` e `stat()` por `lstat()` com `stat.S_ISREG` em `uso_da_janela` (linha 159) e em `retomada_do_limite` (linha 209), para o fifo não travar o `open`; 2 testes `test_sessao_fifo_e_ignorada` (um em `AvisoLimiteConta`, um em `PausaPorLimite`); 2 mutantes novos na spec `v049-ritmo-pausa-limite-2.json` (guarda do link/fifo e da idade, em `uso_da_janela`) e 4 realinhados ao texto novo (2 em `v049-ritmo-pausa-limite.json`, 2 em `v049-ritmo-aviso-limite.json`). Nenhum teste meu; sem commit de teste.
- Vermelho: `bin/forge-testes --vermelho 1ed676a7~1 --modulos test_ritmo` · `vermelho: base=f6357a02ee49 head=b860dd3504e8 módulos=test_ritmo (restrito por --modulos)`; `tests.test_ritmo.AvisoLimiteConta.test_sessao_fifo_e_ignorada · H=ok · B=erro · prova (exceção)` e `tests.test_ritmo.PausaPorLimite.test_sessao_fifo_e_ignorada · H=ok · B=erro · prova (exceção)`; `contagem: não prova (passa na base)=44; prova (exceção)=2`; rc=0.
- Mutação (1.ª tentativa recusada por carga, load1/nproc 1.00 contra o teto 0.75; repetida quando baixou): `bin/forge-mutante tests/mutantes/v049-ritmo-pausa-limite.json tests/mutantes/v049-ritmo-pausa-limite-2.json tests/mutantes/v049-ritmo-aviso-limite.json --base f6357a02ee49` · `base=f6357a02ee49 mb=f6357a02ee49 rev=b860dd3504e8`; pausa-limite: 16 de 16 `morreu` (os 2 novos em `bin/forge-ritmo:159`, os 2 realinhados em :209); aviso-limite: 8 de 8 `morreu` (os 2 realinhados em :160); rc=0, nenhum sobrevivente.
- Cobertura: `bin/forge-mutante --cobertura --base f6357a02ee49` · as duas linhas de guarda mudadas (`bin/forge-ritmo:160` e `:210`) saem `coberta`, com os 6 mutantes (novos e realinhados) provados pela rodada acima; nenhuma sem mutante.
- Janela de carga: sem `cpu.pressure`; `cpu.stat` `usage_usec` 104987632273 ao fim da rodada de mutantes (contador acumulado; sem leitura do início desta revalidação). O veredito é por asserção, não por tempo.
- ci: b860dd3504e8c53ce16a8f957ecbedc79991140e verde

`gh pr checks 1490` no head (`headRefOid` = b860dd35): suíte 10/10, `bateria (python 3.14)`, `bateria (passos)`, `bateria (verificações longas)`, `bateria (suíte verde, falta parecer)`, `teto de pulados`, `catraca (conferência)`, mutação das 3 specs do diff, instalação e `árvore já provada na develop` todos pass; só os checks de push na develop ficam `skipping`.
- suíte: no CI do PR, 10/10 partes pass no head; sem rerrodar.
