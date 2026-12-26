---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-run
commit: 0c32f373dd56b14906a4a15f9e37f125ec188e93
parecer: reprovado
escopo: incremental
bugs_criticos: 1
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: v049, os registros de `.forge/run/` não seguram a cópia terminada (PR 1824, E1.4030)

Reprovado. O A1 da volta anterior foi corrigido, mas outra perda por leitura negada segue no head (A3): repositório aninhado em pasta ignorada, com o `.git` ou o `.git/HEAD` ilegível. A segurança a relatou na E1.4029; o QA a reproduziu por conta própria.

- ci: 0c32f373dd56b14906a4a15f9e37f125ec188e93 verde

Fora `bateria (pareceres)`, `bateria` e `catraca`, que esperam os pareceres.

## Achados
- A2 (recomendado) bin/forge-copia:1201 · Quem fica por arquivo novo ou ignorado recebe só a categoria "mudança ou arquivo novo (ou ignorado)", sem o nome do arquivo: não dá para saber se é autoria.jsonl, parecer ou trabalho. Já era assim na base.
- A3 (bloqueante) bin/forge-copia:1209 · Repositório aninhado sem arquivos, em pasta ignorada, com .git ou .git/HEAD ilegível: o status sai com rc 0 e sem aviso, a cópia com os seis registros sai e o commit dali se perde. A base segurava. Reproduzido.

## Defeito A3
- Severidade: crítica pela escala do QA (perda de dados). Condição rara: exige um `.git` que o dono da limpeza não lê.
- Responsável: autor do corte 1.
- Passos, sem o privilégio de ignorar permissão: cópia de item terminado com os seis registros e `dados/` ignorada; `git init dados/repo` e um commit vazio ali; `dados/repo/.git/HEAD` (caso 1) ou `dados/repo/.git` (caso 2) com modo 000; `varrer --apagar`; devolver a permissão; `varrer --apagar`.
- Esperado: a cópia fica, como na base.
- Obtido na base `fdbe6ab3`: `fica` nas duas rodadas e o commit sobrevive, nos dois casos.
- Obtido no head, caso 1: `apagada ...; limpa e com tudo na origem` já na primeira rodada.
- Obtido no head, caso 2: `não consegui apagar ([Errno 13] ...)`, a cópia vai para o `.lixo` e a rodada seguinte, com a permissão de volta, `terminei .lixo/...` e o commit some.
- Com `.git/objects` ilegível, a cópia ficou nas duas rodadas.
- Correção possível: segurar pelo que a própria limpeza não consegue percorrer (ou por `.git` aninhado), sem depender do aviso do git; o teste cobre os dois casos.

## A1 (volta anterior): corrigido
Mesmos passos, sem `dac_override` e `dac_read_search`, com `.forge/run/sub` em modo 000 e `varrer --apagar` antes e depois de devolver a permissão. No head, o modo 111 deu o mesmo resultado.

| Versão | Com a permissão negada | Com a permissão de volta | Arquivo |
|---|---|---|---|
| base `fdbe6ab3` | fica | fica | sobrevive |
| volta `676dc7ce` | `não consegui apagar`, vai ao `.lixo` | `terminei .lixo/...` | perdido |
| head `0c32f373` | fica, com o aviso do git | fica, por arquivo ignorado | sobrevive |

## Critério → teste → resultado (delta `676dc7ce..0c32f373`)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Pasta que o git não abre segura, com o motivo | 3 testes de `LeituraNegada` e sonda do A1 | modo 000 e 111 | passou |
| `.forge/run` sem leitura segura só a cópia dela | `test_pasta_de_registros_sem_leitura_segura_so_a_copia_dela` | permissão | passou |
| O que não se consegue ler segura a cópia | sonda do repositório aninhado | `.git`, `.git/HEAD`, `.git/objects` | falhou (A3) |
| T1 a T6 do corte 1 | `RegistrosDoForge` | os seis nomes | passou |

## Medida no brinquedo (`varrer --seco`)
Conjunto de 12: 2 limpas, 5 só com os seis registros, 3 também com parecer, 1 também com `autoria.jsonl`, 1 com mudança.

| Versão | Sairiam | Ficam |
|---|---|---|
| base `fdbe6ab3` | 2 | 10 |
| volta `676dc7ce` | 7 | 5 |
| head `0c32f373` | 7 | 5 |

## A mensagem de quem fica explica o motivo?
| Quem fica no head | Mensagem | Explica? |
|---|---|---|
| mudança, parecer, `autoria.jsonl` | mudança ou arquivo novo (ou ignorado) | só a categoria (A2) |
| commit não enviado; stash | commit fora da origem; tem stash | sim |
| pasta ilegível | aviso do `git status` e a primeira linha dele, com a pasta | sim |
| escrita há menos de 60 min | uso recente (menos de 60 min) ou que não consegui ler | sim, mas junta duas causas |

## Testes, vermelho e mutação
- Local, só o teste do delta, sem o privilégio: `tests.test_forge_copia_gerados`, `Ran 11 tests`, `OK`.
- Vermelho antes do verde (rodado pelo QA):
```
vermelho: base=676dc7ceaf4f head=0c32f373dd56 módulos=test_forge_copia_gerados (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-solta-run.md, docs/qa/v049-copia-solta-run.md, docs/reviews/v049-copia-solta-run.md, docs/security/v049-copia-solta-run.md
mantidos no HEAD: tests/mutantes/v049-copia-solta-run-2.json, tests/test_forge_copia_gerados.py
LeituraNegada.test_copia_sem_registros_com_pasta_sem_leitura_segura · H=ok · B=falha · prova (asserção)
LeituraNegada.test_pasta_de_registros_sem_leitura_segura_so_a_copia_dela · H=ok · B=falha · prova (asserção)
LeituraNegada.test_s1_s3_pasta_sem_leitura_segura_com_o_motivo · H=ok · B=falha · prova (asserção)
LeituraNegada.test_s2_o_varrer_apagar_nao_perde_o_trabalho_quando_a_permissao_volta · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=7; prova (asserção)=4
```
- Os 7 que passam na base são os `RegistrosDoForge`, que já existiam.
- Mutação no CI do head, jobs `mutação (specs do diff)`: os 8 mutantes de `tests/mutantes/v049-copia-solta-run.json` e os 2 de `tests/mutantes/v049-copia-solta-run-2.json` saíram `morreu`.
- `forge-mutante --cobertura --base 676dc7ce`: a condição mudada (`bin/forge-copia:1209`) está declarada.

## Não verificado
- `varrer --enviadas` e `--entregues` não rodaram; passam pela mesma `sujeira()`.
- Aviso benigno do git que segure cópia limpa sem necessidade: não sondado.
- Nenhuma cópia real foi limpa nem medida.
