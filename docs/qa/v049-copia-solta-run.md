---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-run
commit: 8451a40f4e02bccdaf5bbfb0c030c13d8452cbff
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: v049, os registros de `.forge/run/` não seguram a cópia terminada (PR 1824, E1.4042)

Aprovado. O A3 da volta anterior não se reproduz no head: o repositório aninhado ilegível segura a cópia e o commit sobrevive nas duas rodadas. Delta lido: `0c32f373..8451a40f`.

- ci: 8451a40f4e02bccdaf5bbfb0c030c13d8452cbff verde

Fora `bateria (espera parecer)`, que aguarda os pareceres.

## Achados
- A2 (recomendado) bin/forge-copia:1225 · Quem fica por arquivo novo ou ignorado recebe só a categoria "mudança ou arquivo novo (ou ignorado)", sem o nome do arquivo: não dá para saber se é autoria.jsonl, parecer ou trabalho. Já era assim na base.

## A3 (volta anterior): corrigido
Passos repetidos sem `dac_override` e `dac_read_search`: seis registros, `dados/` ignorada com repositório e um commit, modo 000, `varrer --apagar`, permissão devolvida, `varrer --apagar`.

| Parte ilegível | base `fdbe6ab3` | `0c32f373` | head `8451a40f` |
|---|---|---|---|
| `dados/repo/.git/HEAD` | fica, commit vivo | apagada na 1ª rodada | fica, commit vivo |
| `dados/repo/.git` | fica, commit vivo | vai ao `.lixo`, commit perdido | fica, commit vivo |
| `dados/repo/.git/objects` | fica, commit vivo | fica, commit vivo | fica, commit vivo |

Sondas extras no head, com `limpar`: modos 000, 111, 444 e 222 em `dados`, `dados/repo`, `dados/repo/.git` e `.git/HEAD` dele; `.git/logs`, `.git/refs`, `.git/packed-refs`, `.git/info/exclude` e `.git/objects` da própria cópia. Nos 22 casos a cópia ficou (rc 2).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Repositório aninhado que o git cala segura | 2 testes de `GitAninhado` e sonda do A3 | `.git` pasta, arquivo, link; sem leitura | passou |
| `.git` da cópia sem leitura segura | `test_git_da_copia_sem_leitura_segura` | reflog e worktree ligada | passou |
| Link não é seguido e a cópia limpa sai | `test_link_versionado_nao_e_seguido_e_a_copia_sai` | link com e sem alvo | passou |
| O aviso do git diz o que fazer | `test_o_aviso_do_git_diz_o_que_fazer` e sonda | permissão | passou |
| Submódulo gravado na janela segura antes do rename | `Apagar.test_s2_submodulo_depois_da_leitura_do_indice` | corrida | passou |
| T1 a T6 do corte 1 | `RegistrosDoForge` | os seis nomes | passou |

O valor esperado trocado no teste de submódulo confere: a cópia fica, o filtro não roda e `sub/f` sobrevive; só mudou a guarda que responde primeiro.

## Medida no brinquedo (`varrer --seco`)
Conjunto de 12: 2 limpas, 5 só com os seis registros, 3 também com parecer, 1 também com `autoria.jsonl`, 1 com mudança.

| Versão | Sairiam | Ficam |
|---|---|---|
| base `fdbe6ab3` | 2 | 10 |
| `0c32f373` | 7 | 5 |
| head `8451a40f` | 7 | 5 |

## A mensagem ensina a sair?
| Caso | Mensagem pede | Seguindo a instrução |
|---|---|---|
| aviso do `git status` (pasta ignorada sem leitura) | corrigir o que o aviso aponta, como a permissão ou o `.gitattributes`, e repetir | permissão devolvida: a cópia vazia ali saiu |
| pasta que não abre em `.git/logs` | devolver a permissão de leitura e repetir | saiu |
| repositório aninhado ilegível | conferir commit e stash; sem trabalho ali, tirar esse `.git` | com commit vivo, fica |

Num repositório aninhado legível e ignorado, a cópia fica pela categoria do A2; sem o `.git` dele e sem arquivo ali, saiu.

## Testes, vermelho e mutação
- Local, só o delta: `tests.test_forge_copia_gerados`, `Ran 16 tests`, `OK`; o teste alterado de `test_forge_copia_varrer`, `Ran 1 test`, `OK`.
- Vermelho antes do verde (rodado pelo QA):
```
vermelho: base=0c32f373dd56 head=8451a40f4e02 módulos=test_forge_copia_gerados (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-solta-run.md, docs/qa/v049-copia-solta-run.md, docs/reviews/v049-copia-solta-run.md, docs/security/v049-copia-solta-run.md
mantidos no HEAD: tests/mutantes/v049-copia-solta-run-2.json, tests/mutantes/v049-copia-solta-run-3.json, tests/test_forge_copia_gerados.py, tests/test_forge_copia_varrer.py
GitAninhado.test_git_aninhado_legivel_que_o_status_nao_mostra_segura · H=ok · B=falha · prova (asserção)
GitAninhado.test_git_da_copia_sem_leitura_segura · H=ok · B=falha · prova (asserção)
GitAninhado.test_repositorio_aninhado_ilegivel_fica_nas_duas_rodadas_e_o_commit_sobrevive · H=ok · B=falha · prova (asserção)
LeituraNegada.test_o_aviso_do_git_diz_o_que_fazer · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=12; prova (asserção)=4
```
- Os 12 que passam na base são os que já existiam e o do link, guarda contra segurar demais (mutantes das linhas 1203, 1206 e 1208).
- Mutação no CI do head, jobs `mutação (specs do diff)` das três specs de `tests/mutantes/v049-copia-solta-run*.json`: os 20 mutantes saíram `morreu`.
- `forge-mutante --cobertura --base 0c32f373`: as linhas 1203, 1206, 1208 e 1272 saem cobertas; o `except` e o `no_git` têm mutante que morreu no CI.

## Não verificado
- `varrer --enviadas` e `--entregues` não rodaram; passam pela mesma `sujeira()`.
- Aviso benigno do git por `.gitattributes` que segure cópia limpa: não sondado.
- Cópia de worktree (`.git` como arquivo na raiz): sem sonda própria nesta volta.
- Nenhuma cópia real foi limpa nem medida.
