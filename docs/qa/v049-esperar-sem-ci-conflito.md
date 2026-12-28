---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-sem-ci-conflito
commit: 7aca13679d5e5687f454c5540f263bded7bd8a90
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v049 E1.4325 (PR 1909, espera sem CI e conflito)

Base 6430cd18101d921b9ab09cd61565849a8c3fcd59. Entrega: skill `esperar-estado`, um teste novo e um fragmento de changelog.

- ci: 7aca13679d5e5687f454c5540f263bded7bd8a90 verde

afrouxamento real: não. O laço do PR não muda; a linha `fim=sem-ci` ganha uma leitura antes da anterior, que permanece; o teste novo só acrescenta exigência; a spec de mutante entrou e saiu dentro do próprio PR, sem diferença contra a base. Os trechos encurtados (descrição, regras 4 e 6, título do laço) não retiram obrigação: a espera pelo `rc=` segue escrita na seção do envio longo.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: no `fim=sem-ci`, ler o `mergeStateStatus` antes de procurar a rodada | CT-01, CT-02 | PR sem rodada | passou |
| CA-2: `DIRTY` traz a base e envia; os demais estados procuram a rodada | CT-01, CT-03 | valor diferente de `DIRTY` | passou (`DIRTY` não visto em PR real) |
| CA-3: um comportamento, até 150 linhas, laço inalterado | CT-04 | n/a | passou |

## Cenários e resultado real
- CT-01, teste novo contra o texto antigo: `bin/forge-testes --vermelho 6430cd18101d921b9ab09cd61565849a8c3fcd59 --modulos test_esperar_estado`. Os 34 testes passam no head; o novo cai na base.

```text
vermelho: base=6430cd18101d head=7aca13679d5e módulos=test_esperar_estado (restrito por --modulos)
revertidos à base: changelog.d/v049-esperar-sem-ci-conflito.md, skills/esperar-estado/SKILL.md
mantidos no HEAD: tests/test_esperar_estado.py
tests.test_esperar_estado.LacoDoPr.test_a_skill_manda_ler_o_estado_do_pr_antes_de_procurar_a_rodada · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=33; prova (asserção)=1
```

- CT-02, a skill ao pé da letra, só leitura do GitHub:
  - PR verde (1907): o laço saiu `fim=checks:0`, com 24 checks `pass` e 5 `skipping`; a tabela manda relatar.
  - PR 1909 depois do envio dos outros pareceres (head 030d00b9, CI na fila): o laço saiu `fim=teto` com 13 checks pendentes; a tabela manda repetir.
  - Caminho sem CI: não havia PR aberto sem checks na lista lida. O `fim=sem-ci` do laço foi exercitado só com `gh` falso (`test_pr_recem_aberto_sem_checks_espera_e_sem_rodada_sai_com_sem_ci`). Os comandos da linha foram rodados no PR 1909: `gh pr view 1909 --json mergeStateStatus` respondeu `BLOCKED` e `gh run list --branch melhoria/v049-esperar-sem-ci-conflito` listou as rodadas.
- CT-03, premissa do conflito, por leitura dos gatilhos: `ci.yml`, `catraca.yml` e `obsoletas.yml` usam `pull_request`, que a forja não dispara em PR com conflito; `espera.yml` depende de rodada concluída e `pareceres.yml` de status. Um head em conflito fica sem check e chega à linha `fim=sem-ci`. Nenhum PR ou conflito foi criado.
- CT-04, diff contra a base: 3 arquivos, 13 linhas acrescentadas e 5 retiradas; nenhum bloco de comando mudou.
- Mutação: a do CI do head (`mutação (specs do diff)` com sucesso); o diff final não tem spec e não muda linha de guarda em código.

## Observação
A descrição do PR ainda diz que há mutante declarado; o commit 7aca13679 retirou a spec. Cabe corrigir o texto do PR antes do merge.

## Limites
Não visto em PR real: o valor `DIRTY` e a saída `fim=sem-ci`. Suíte completa não rodada à mão; vale o CI do head.
