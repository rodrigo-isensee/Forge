---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-diz-certo
commit: 3f64137bfeb77d7f5f0741ac00e643b3d035c2f5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049, `deps --selar` diz o que aconteceu (PR 1664, E1.3396)

- ci: 3f64137bfeb77d7f5f0741ac00e643b3d035c2f5 verde

`gh pr checks 1664` no head `3f64137b`: suíte (10 partes), verificações longas, instalação, catraca e os 3 jobs `mutação (specs do diff)` passaram; só `bateria (espera parecer)` estava pendente.

## Critério → teste → resultado
Critérios tirados da etapa E1.3393 e das três perguntas do brief. Não há especificação em `docs/ux/` para este pedido. Os testes são da classe `Promover` de `tests/test_forge_copia_deps.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: prévia e execução dão o mesmo motivo para modelo, âncora e `.novo` já existentes | `test_seco_preve_o_que_ja_existe` (12 casos: os 3 alvos em pasta vazia, link, link quebrado e arquivo) | cada tipo no lugar | passou |
| CA-2: `deps` ou a pasta das âncoras como link dá o mesmo motivo e código 1 | `test_seco_preve_a_pasta_que_e_link` | nível que é link | passou |
| CA-3: falha só na `.uso` sai como `promovida` com aviso, código 0, e a cópia nova usa o modelo | `test_marca_de_uso_que_nao_grava_nao_diz_recusada`, `test_marca_de_uso_antiga_que_nao_sai_nao_diz_recusada` | disco cheio; `.uso` que é pasta | passou |
| CA-4: sem conflito o comportamento é o mesmo | `test_promove_e_a_copia_nova_usa_o_modelo`, `test_espera_integra_promoveria_sem_escrever_nada`, `test_ancora_que_nao_grava_segue_recusada` | falha antes da âncora | passou |
| CA-5: a prévia não escreve nem lê a pasta corrente | `test_seco_que_promoveria_nao_escreve_nem_le_a_pasta_corrente` | `deps` e âncoras ausentes e vazias | passou |

## Cenários e resultado real
Vermelho (`bin/forge-testes --vermelho de2284e2 --modulos test_forge_copia_deps`), saída filtrada: cabeçalho, testes que provam e contagem.

```
vermelho: base=de2284e2939d head=3f64137bfeb7 módulos=test_forge_copia_deps (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-selar-diz-certo.md
Promover.test_marca_de_uso_antiga_que_nao_sai_nao_diz_recusada · H=ok · B=falha · prova (asserção)
Promover.test_marca_de_uso_que_nao_grava_nao_diz_recusada · H=ok · B=falha · prova (asserção)
Promover.test_seco_preve_a_pasta_que_e_link · H=ok · B=falha · prova (asserção)
Promover.test_seco_preve_o_que_ja_existe · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=95; prova (asserção)=4
```

Sondas à mão, fora dos testes do autor, no head (prévia e execução lado a lado):

| Sonda | Prévia | Execução |
|---|---|---|
| `deps` é arquivo | `recusaria`, `Not a directory`, código 1 | `recusada`, mesmo motivo, código 1 |
| pasta das âncoras é arquivo | `recusaria`, `Not a directory`, código 1 | `recusada`, mesmo motivo, código 1 |
| modelo é pasta com conteúdo | `recusaria`, já existe | `recusada`, já existe |
| âncora é FIFO | `recusaria`, já existe | `recusada`, já existe |
| `.uso` é pasta | `promoveria` | `promovida`, com o aviso |

Mutação: não rodou à mão (máquina carregada, por ordem da tarefa). A prova é o CI do head, com `pass` nos jobs `mutação (specs do diff)` de `v049-copia-selar-diz-certo.json`, `-2.json` e `v049-copia-selar-promove-3.json`. A saída desses jobs não foi colada: o log fica num host que o sandbox não liberou.

`bin/forge-mutante --cobertura --base de2284e2`: as condições mudadas em `bin/forge-copia` saem todas como `coberta`. Os trechos das specs que apontam para `bin/forge-copia` (642) ocorrem exatamente uma vez cada no head.

## Permissões e acessibilidade
A guarda de fora do sandbox e a trava não mudaram. Não há interface; acessibilidade não se aplica.

## Limites declarados, sem achado
- Duas esperas completas da mesma chave: a prévia diz `promoveria` para as duas e a execução recusa a segunda (lido no código; declarado no PR).
- Montagem diferente e disco cheio antes da âncora só aparecem na execução.
