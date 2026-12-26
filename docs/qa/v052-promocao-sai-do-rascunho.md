---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-sai-do-rascunho
commit: 2fef098e3914c450b7108fc9bd8d557000b301a7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-26
---
# QA: v052, promoção sai do rascunho (PR 1807, E900.426)

Aprovado no domínio do QA: a promoção aprovada passa, os estados errados testados são recusados, e item na develop e PR da main seguem iguais à base. Ficam dois achados baixos, de mensagem.

- ci: 2fef098e3914c450b7108fc9bd8d557000b301a7 verde
  (check-runs do head de código todos em success ou skipped, lidos por `gh api .../commits/<sha>/check-runs`, com `bateria (python 3.14)`, as 10 partes da suíte e os 3 jobs de mutação; o head da branch já traz o parecer de outro portão.)

## Afrouxamento real

**Sim**, e é o pedido (E900.397/E900.398). Na base `385cc24ba`, `gh pr ready` e `gh pr merge` de `promocao/<versão>` saem com rc 2 (pedem parecer com o nome da branch); no head, saem com rc 0 quando a conferência da promoção passa. Fora desses dois comandos, nas sondas abaixo, veredito e mensagem não mudaram. O `timeout` maior no `hooks.json` não alonga o prazo interno dos outros comandos. O título do PR declara `[afrouxa-regra: R-CONFORMIDADE]`; o rótulo é do dono.

## Achados

- A1 (recomendado) hooks/parecer.py:1010 · a recusa corta o motivo da conferência em 170 caracteres: sem retro, ou com vários problemas, a mensagem acaba antes de dizer o que falta. Pôr o que falta no começo ou alargar o corte.
- A2 (recomendado) hooks/parecer.py:1051 · a recusa por check do merge não diz qual check falta, está pendente ou vermelho; manda rodar `gh pr checks`. Nomear os checks na própria mensagem.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Promoção aprovada sai do rascunho e é mesclada (métrica: de 1 recusa para 0) | `Aprovada` (2 testes); sonda base × head | marca aprovada, com e sem branch local | passou |
| Estado errado é recusado | `Recusadas` (testes de commit, parecer, base, PR, versão, refs locais, checks, leitura) | cada leitura e cada condição | passou |
| Recusa diz o que falta | sonda de mensagens | vários problemas juntos | parcial (A1, A2) |
| Prazo longo só nos dois comandos, e vencido recusa | `Prazo` (3 testes); sonda com `gh` parado | 39 s passa, 40 s recusa; leitura de 8 s | passou |
| Item na develop e PR da main iguais à base | sonda de paridade (13 comandos) | rc e mensagem | passou |
| Nos projetos nada muda | `test_no_projeto_a_promocao_segue_pelo_parecer` | `.forge/versao` | passou |

## Cenários e resultado real

Repositório de brinquedo com remoto local e `gh` falso; nenhum PR, rótulo ou envio real nas promoções.

- **Passam (rc 0):** `ready` e `merge --merge`; com `cd` literal antes (`;` ou quebra de linha), `</dev/null`, `2>&1`, comentário no fim, `-d`.
- **Recusados (rc 2), com a forma certa na mensagem:** com `| tail`, com `timeout` na frente, nome entre aspas, `--subject`.
- **Recusados (rc 2), com o motivo:** check obrigatório ausente; check cancelado; `gh pr checks` saindo com erro; retro dos erros ausente; parecer reprovado com CHANGELOG quebrado e fragmento pendente; `gh` parado (`não li o PR (TimeoutExpired)`, 8,7 s).
- **Cadeia de hooks do Bash:** `ready` passa em `conformidade`, `parecer` e `pesado`; o `merge` segue restrito ao papel pelo `conformidade` (não muda).
- **Nomes reais dos checks:** o PR 1778 (promoção anterior, leitura) traz `bateria`, `bateria (python 3.14)` e `catraca` em pass, e os demais em pass ou skipping, o que a regra nova aceita.

## Tempo dos comandos comuns

Mediana de 7 rodadas, base → head. `ls`, `git status`, `gh pr view`, `gh pr ready develop`: 0,16 a 0,21 s → 0,20 s. `ready` e `merge` de branch de trabalho: 0,54/0,44 s → 0,50/0,54 s. As diferenças mudam de sinal entre rodadas: sem piora mensurável. A promoção no brinquedo leva de 1,0 a 2,7 s; no repositório real a conferência é a medida no pedido (cerca de 15 s), não repetida aqui.

Janela de carga (`cpu.stat`, sem `cpu.pressure` no kernel), 00:21:51 a 00:23:24: `usage_usec` 199594218701 → 199968802848, `throttled_usec` 124834597470 → 125073749399, períodos estrangulados 935 de 936. A máquina estava estrangulada: vale a comparação entre base e head, não o valor absoluto.

## Vermelho antes do verde

`bin/forge-testes --vermelho 385cc24bad05dbf6d3e3bdc3adcbd1b10703501e --modulos test_hook_promocao_sai_do_rascunho`

```
vermelho: base=385cc24bad05 head=9b4e0781daee módulos=test_hook_promocao_sai_do_rascunho (restrito por --modulos)
revertidos à base: changelog.d/v052-promocao-sai-do-rascunho.md, docs/security/v052-promocao-sai-do-rascunho.md, hooks/_comum.py, hooks/hooks.json, hooks/parecer.py
contagem: não prova (passa na base)=6; prova (API ausente)=2; prova (asserção)=14
```

Os 22 testes passam no head (`H=ok`). Os 6 que passam na base são testes de recusa, que a base já recusava; quem prova cada um são os mutantes. O `9b4e0781d` só acrescenta um parecer em `docs/`. Teste tocado em `tests/test_hooks.py` (`-k timeout`): 4 rodaram, OK.

## Mutantes

`bin/forge-mutante --cobertura --base 385cc24ba…`: toda linha de guarda listada sai `coberta` (39 mutantes nas 3 specs). A rodada local das specs não executou (o semáforo recusou duas vezes, `CPU estrangulada no cgroup`); vale o CI do head `2fef098e3`: `mutação (specs do diff)` em success para `v052-promocao-sai-do-rascunho.json`, `-2.json` e `-3.json`.
