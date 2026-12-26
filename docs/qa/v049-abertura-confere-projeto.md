---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abertura-confere-projeto
commit: bf6fa8b25d67f3da6ed82cb58fe9fd503135f795
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 2
data: 2026-12-26
---
# QA: conferência do projeto na abertura (v049 E1.4027, PR 1825)

Reprovado por um defeito: a abertura feita numa subpasta de um projeto comum deixa de ganhar a branch `forge/upgrade-<versão>`, sem linha no registro. Na base, ganhava. Nos demais cenários a sessão abre e o resultado é o prometido.

- ci: bf6fa8b25d67f3da6ed82cb58fe9fd503135f795 verde

Lido por `gh pr checks 1825` com o head nesse sha: suíte (10 partes), instalação, mutação, catraca, teto de pulados e `bateria (pareceres)` com `pass`; só `bateria (espera parecer)` pendente.

## Achados
- A1 (bloqueante) bin/forge_sempre_atual.py:890 · abertura numa subpasta de projeto comum (escopo do usuário) deixa de criar a branch: sem `.git` na própria pasta, sai calada e sem registro. Na base a branch nascia. Procurar o `.git` pelas pastas de cima, com a mesma conferência, e testar.
- A2 (recomendado) bin/forge_sempre_atual.py:866 · aviso do git no stderr (ex.: chave obsoleta na config do usuário) se mistura à resposta e o registro diz "o git não chega ao .git do projeto". A base também não criava a branch, calada; o motivo agora registrado está errado.
- A3 (recomendado) bin/forge_sempre_atual.py:892 · a conferência vem antes de ver `origin` e `.forge/versao`: pasta sem remoto, ou que não é projeto do Forge, com filtro local ou submódulo, passa a registrar `falhou:modelo` onde a base não registrava nada.

## Passos do defeito (severidade média; dono: python-backend)
1. Projeto comum, com `origin/develop` e `.forge/versao` abaixo da versão publicada; plugin no escopo do usuário.
2. Criar a subpasta `app` e abrir nela, com o plugin a subir nesta rodada.
3. Esperado (base e promessa do PR, "o projeto comum segue como hoje"): branch `forge/upgrade-0.47.2`.
4. Obtido: plugin atualizado, nenhuma branch, registro só com `atualizado`.

O atalho passa a pasta corrente como projeto, então a subpasta chega à ferramenta como está.

## Plano
Caminho feliz: projeto comum e worktree. Bordas: nome com acento e espaço, pasta aberta por link, subpasta, config local sem filtro. Recusas: filtro, `.git` que não se resolve pelo disco. Sem git: pasta solta. Permissões e acessibilidade: n/a (ferramenta de linha de comando, sem tela).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Projeto comum não nota diferença | brinquedo "comum" e variações; `test_projeto_comum_recebe_a_branch` | raiz do projeto, subpasta | falhou na subpasta (A1) |
| Worktree segue como hoje | brinquedo "worktree"; `test_worktree_do_projeto_recebe_a_branch` | caminhos absolutos e relativos | passou (relativos recusam, previsto no PR) |
| Filtro só do usuário segue como hoje | brinquedo; `test_filtro_so_na_config_do_usuario_recebe_a_branch` | config fora do repositório | passou |
| Filtro na config do repositório recusa | brinquedo; `test_filtro_na_config_do_projeto_e_recusado` | repositório, cópia de trabalho, include | passou |
| Quem não passa continua abrindo | brinquedo, todas as recusas | n/a | passou |
| Pasta sem repositório sem falha | brinquedo; `test_pasta_sem_repositorio_segue_sem_registro_de_falha` | pasta vazia | passou |

## Cenários e resultado real
Projetos de brinquedo sobre o mundo de teste de `tests/test_sempre_atual.py` (CLI dublada, git real 2.53), rodados na base `e7d5f2d2` e no head. Não abri sessão real do Claude: "abre" é a rodada terminar com rc 0 e o plugin atualizado, o que se viu em todos os cenários, nas duas árvores. Onde a branch nasceu no head, o registro traz só `atualizado`.

| Cenário | Base: branch | Head: branch | Registro no head, além de `atualizado` |
|---|---|---|---|
| comum (projeto e usuário) | nasce | nasce | nada |
| nome com acento e espaço; aberto por link | nasce | nasce | nada |
| worktree | nasce | nasce | nada |
| worktree com caminhos relativos | nasce | não | `.git` não se resolve pelo disco |
| filtro local (projeto e usuário); por include local | nasce | não | a config do projeto define filtro |
| filtro só na config do usuário | nasce | nasce | nada |
| hooksPath e autocrlf locais; worktreeConfig sem filtro | nasce | nasce | nada |
| submódulo; `--separate-git-dir`; `.git` por ligação | nasce | não | `.git` não se resolve pelo disco |
| pasta sem repositório (projeto e usuário) | não | não | nada |
| subpasta do projeto (projeto e usuário) | nasce | **não** | **nada** (A1) |
| aviso no stderr do git | não | não | o git não chega ao `.git` do projeto (A2) |
| sem `origin` e com filtro local | não | não | a config do projeto define filtro (A3) |

Não verificado: `forge-upgrade` à mão nos projetos recusados.

## Testes, vermelho e mutação
- `python3 -m unittest tests.test_sempre_atual.ConfereOProjeto tests.test_atualizar_grava_git_neutro.Buscar`: `Ran 11 tests`, `OK`.
- `bin/forge-testes --vermelho e7d5f2d2bc35807db5c8f721c2b83a694889bce7 --modulos test_sempre_atual`, saída final (o corte das últimas linhas perdeu o cabeçalho):

```
contagem: não prova (passa na base)=180; prova (asserção)=6
rc=0
```

- Os seis, conferidos à parte com o teste do head sobre a base: `Ran 9 tests`, `FAILED (failures=10)` (contando subtestes); falham `config_que_nao_se_le`, `filtro_na_config_do_projeto`, `git_que_chega_a_outro_repositorio`, `git_que_falha_com_a_resposta_certa`, `git_que_nao_se_resolve_pelo_disco` e `pasta_sem_repositorio`; passam os três que fixam o que não muda.
- `bin/forge-mutante --cobertura --base e7d5f2d2...`: as seis linhas de guarda (864, 867, 870, 872, 890, 893) saem `coberta`, rc=0.
- Mutação pelo CI do head (job "mutação (specs do diff)", `tests/mutantes/v049-abertura-confere-projeto.json`): 8 de 8 `morreu`, nas linhas 864, 867 (duas), 870, 872 (duas), 890 e 893.
- Nenhum teste abre de uma subpasta: por isso o A1 passa com tudo verde.
