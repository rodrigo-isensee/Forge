---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-adotar-status-sem-filtro
commit: 8ec6b9661d8e3154bc5d79626810975cf9705327
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-24
---
# QA: v049, diagnóstico do forge adotar (PR 1727, E1.3838)

Aprovado. afrouxamento real: não.

- ci: 8ec6b9661d8e3154bc5d79626810975cf9705327 verde

No head, só o check `bateria` esperava o parecer. `bin/`, `tests/` e `changelog.d/` têm o mesmo diff no código já revisado (8fd150bbf) e neste head.

## Achados
- A1 (recomendado) bin/forge-adotar:129 · Submódulo com `ignore = all` e commit novo: antes seguia, agora conta 1 não salvo e para; `git status` sai vazio e `git stash` não tem o que guardar. Reproduzido. Sugestão: a mensagem citar o submódulo.
- A2 (recomendado) bin/forge-adotar:205 · Filtro na config do projeto: arquivo já salvo pode contar como não salvo, e commit ou stash não resolvem; um `git status` do usuário limpa. Reproduzido; mesmo item do A1 do review (um cartão só).

## Perguntas do brief
Sondas em projetos descartáveis, `bin/forge-adotar` da base `d0b4f7998` e do head, git 2.53.0.

| Projeto | Base | Head | Mensagem |
|---|---|---|---|
| limpo | nenhum não salvo | igual | clara |
| com mudança | 1 arquivo, para | igual | clara |
| com arquivo novo | 1 arquivo, para | igual | clara |
| sem commit | para, pede o primeiro commit | igual | clara |
| submódulo limpo ou não inicializado | nenhum | nenhum fora dos submódulos, com aviso | clara |
| submódulo com conteúdo solto | 1 arquivo, para | segue, com aviso | clara, como o PR declara |
| submódulo com commit novo | 1 arquivo, para | para, com aviso | clara |
| submódulo `ignore = all` com commit novo | nenhum | para | A1 |
| filtro na config do projeto | nenhum | 1 arquivo, para | A2 |
| pasta fora do git, config quebrada | diz que não está no git | o mesmo, mais a causa possível de leitura | entende-se |

Com o "s" digitado num terminal e submódulo com conteúdo solto: a branch `chore/adotar-forge` foi criada e o conteúdo do submódulo ficou como estava.

## Critério → teste → resultado
| Critério | Teste (`tests/test_adotar.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| programa da config do projeto lido não roda | `ConfigDoRepositorioLido`, casos de config | nome fora do ASCII e do UTF-8, include, worktree, subpasta | passou |
| configuração do usuário segue valendo | `test_filtro_global_do_usuario_segue_valendo` | filtro obrigatório | passou (guarda de regressão) |
| falha do git impede a adoção | `test_status_ou_lista_que_falha_vira_impedimento` e os dois de falha depois | falha antes e depois do "s" | passou |
| submódulo não é lido e o texto diz | `test_submodulo_nao_e_lido_e_o_diagnostico_diz` | 0 e 1 submódulo, commit novo | passou |
| nome fora do UTF-8 não quebra | os dois `test_nome_de_..._fora_do_utf8_nao_quebra` | byte fora do UTF-8 | passou |

Acessibilidade: não se aplica (saída de terminal). Permissão: só o "s" no terminal altera; `test_sem_terminal_nao_aplica` passa.

## Execução
- `python3 -m unittest tests.test_adotar`: 42 testes, OK.
- `bin/forge-testes --vermelho d0b4f7998b8f5a1c3818c03fbb2b3b409e6b660d --modulos test_adotar`, saída 0:
```
vermelho: base=d0b4f7998b8f head=8ec6b9661d8e módulos=test_adotar (restrito por --modulos)
revertidos à base: bin/forge-adotar, changelog.d/v049-adotar-status-sem-filtro.md, docs/reviews/v049-adotar-status-sem-filtro.md, docs/security/v049-adotar-status-sem-filtro.md
contagem: não prova (passa na base)=25; prova (asserção)=17
```
  As 17 provas são de `ConfigDoRepositorioLido`. Das 25 restantes, 24 são testes que já existiam e 1 é a guarda do filtro do usuário.
- `bin/forge-mutante --cobertura --base d0b4f7998b8f5a1c3818c03fbb2b3b409e6b660d`: nenhuma condição mudada sem mutante declarado. A rodada de mutantes não foi feita aqui; vale a do CI do head, com os 4 jobs de mutação das specs do diff aprovados.

## Afrouxamento
Não: nenhuma regra, trava ou teste da fábrica sai ou enfraquece; os testes só cresceram e as duas specs antigas acompanham as linhas mudadas. A adoção passa a seguir com conteúdo solto em submódulo, mudança de produto declarada no PR e avisada na tela.

## Limites
- O gancho definido na config só é exercitado de verdade do git 2.54 em diante; aqui o teste confere a opção passada ao git.
- A versão mínima declarada (2.31) não foi testada.
