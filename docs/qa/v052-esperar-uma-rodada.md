---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-uma-rodada
commit: 6455ec35d7eb05e2a7ec915b9bec296820b93599
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, forma pronta para esperar uma rodada do CI (PR 1946, E900.714)

- ci: 6455ec35d7eb05e2a7ec915b9bec296820b93599 verde
<!-- Lido em `gh pr checks 1946`: pendentes só os que esperam este parecer; rodada 52473955497 com as 10 partes da suíte verdes. -->

afrouxamento real: nenhum. O diff muda texto de skill, um teste e o fragmento do changelog. Nenhum hook, portão, teste anterior nem lista de `tests/config.json` muda; os três cortes de palavras na `SKILL.md` não tiram instrução.

## Achados
- A1 (recomendado) skills/esperar-estado/envio-longo.md:50 · `fim=vermelho` manda só `--log-failed`, que mostra passos com falha; em rodada pulada, neutra ou que espera aprovação não há passo com falha. Dizer para ler antes `gh run view <n>`.
- A2 (recomendado) skills/esperar-estado/envio-longo.md:51 · `fim=cancelada` supõe rodada substituta; no cancelamento à mão não há, e a lista por branch mistura workflows. Dizer: a do mesmo workflow; sem ela, relate.

## Plano
Escopo: a forma pronta, a tabela de saídas, o ponteiro na `SKILL.md` e o código 5 do `bin/forge-fechar`. Não há especificação de UX; os critérios vêm do brief. O código já existia quando o plano foi escrito (sem plano antecipado).

- Caminho feliz: rodada verde, na primeira leitura e na quinta.
- Bordas: cada conclusão final que não é `success`, inclusive vazia; estados não finais até o teto.
- Erros: 404, rede, 502 depois de uma leitura em andamento.
- Permissões: o laço em primeiro plano, pelos hooks da sessão, com o papel de QA.
- Acessibilidade: não se aplica (sem tela).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 laço do texto em cada saída | CT-01, CT-02 | conclusão vazia; 404 x outro erro | passou |
| CA-2 espera até o fim, com prazo | CT-03 | 5 leituras, 5 pausas de 30 s; fim na quinta | passou |
| CA-3 tabela leva ao próximo passo | CT-04 | rodada sem passo com falha; sem substituta | passou, com A1 e A2 |
| CA-4 código 5 do fechamento | CT-05 | só depois do merge | passou |
| CA-5 nenhum controle mais fraco | CT-06 | n/a | passou |

## Cenários e resultado real
CT-01, sonda própria com o laço extraído do `envio-longo.md`, `gh` e `sleep` falsos, o `--jq` aplicado pelo `jq` real:

```
verde: fim=verde rc=0 leituras=1
failure, timed_out, skipped, neutral, startup_failure, action_required, stale, vazio: fim=vermelho rc=0 leituras=1
cancelled: fim=cancelada rc=0
HTTP 404: fim=inexistente rc=0
erro de rede, HTTP 502: fim=erro rc=0
em andamento e depois HTTP 502: fim=erro rc=0 leituras=2
queued, in_progress, waiting: fim=teto rc=1 leituras=5 pausas=30,30,30,30,30
em andamento 4 vezes e success: fim=verde rc=0 leituras=5
```

CT-02, o mesmo laço com o `gh` real (2.106.0), só leitura: rodada 52473955497 `fim=verde`; 52461455674 `fim=vermelho`; 52449492969 `fim=cancelada`; número 1 `fim=inexistente`. Os hooks da sessão deixaram passar.

CT-03: 150 s de pausa por chamada, abaixo de 170 s; 20 chamadas somam os 50 min que a tabela diz. O erro de leitura encerra na primeira ocorrência, e a tabela manda relatar, como no laço do PR.

CT-04: `verde`, `inexistente`, `erro` e `teto` levam a um passo executável. O número sai de `gh run list --branch <branch>`, conferido na develop. `vermelho` e `cancelada`: A1 e A2. O `--log-failed` na rodada vermelha real não foi lido: o sandbox recusou o host do log, e o brief veda liberá-lo.

CT-05: no `bin/forge-fechar`, o código 5 sai só depois do merge (item, lote, laço e `--sem-limpar`); antes do merge, CI não verde sai com 1. Confere com o texto.

CT-06: ver a linha `afrouxamento real:`.

## Testes do pedido
`python3 -B -m unittest tests/test_esperar_estado.py`: 45 testes, OK.

`bin/forge-testes --vermelho 369936645a0be5df04d9ceacf4a6b5fd59ad591a --modulos test_esperar_estado`, saída 0:

```
vermelho: base=369936645a0b head=6455ec35d7eb módulos=test_esperar_estado (restrito por --modulos)
revertidos à base: changelog.d/v052-esperar-uma-rodada.md, skills/esperar-estado/SKILL.md, skills/esperar-estado/envio-longo.md
mantidos no HEAD: tests/test_esperar_estado.py
contagem: não prova (passa na base)=34; prova (asserção)=11
```

Os 11 que provam são os 10 de `LacoDaRodada` e o do código 5; os 34 restantes já existiam ou só conferem os hooks. Mutação: sem spec, porque o diff não muda linha de guarda em código.
