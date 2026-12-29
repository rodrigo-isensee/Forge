---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abertura-confere-projeto
commit: fb85981ea1edade8bdbd643c170d057eeb04329c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: conferência do projeto na abertura (v049 E1.4038, PR 1825)

Aprovado. Os três achados da volta anterior (A1 bloqueante, A2 e A3 recomendados, no head `bf6fa8b2`) não se reproduzem mais. Conferido só o delta até o head acima.

- ci: fb85981ea1edade8bdbd643c170d057eeb04329c verde

Lido por `gh pr checks 1825` com o head nesse sha: suíte (10 partes), instalação, mutação (2 specs), catraca, teto de pulados e `bateria (pareceres)` com `pass`; só `bateria (espera parecer)` e `pareceres` pendentes (faltam os pareceres).

## Plano
Caminho feliz: projeto comum e worktree. Bordas: nome com acento e espaço, pasta aberta por link, subpasta funda, config local sem filtro, repositório aninhado. Recusas: filtro, `.git` que não se resolve pelo disco, git que não chega ao `.git`. Fora do Forge: pasta solta e repositório sem `.forge/versao`. Permissões e acessibilidade: n/a (ferramenta de linha de comando, sem tela).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Projeto comum não nota diferença, na raiz ou em subpasta (A1) | brinquedo; `test_subpasta_do_projeto_recebe_a_branch`, `test_git_roda_na_raiz_conferida` | raiz, subpasta funda, link | passou |
| Worktree segue como hoje | brinquedo; `test_worktree_do_projeto_recebe_a_branch` | subpasta de worktree | passou |
| Aviso do git não vira recusa (A2) | brinquedo; `test_aviso_do_git_nao_se_mistura_a_resposta` | saída de erro do git | passou |
| Quem não teria branch não registra falha de filtro (A3) | brinquedo; `test_quem_nao_e_projeto_do_forge_com_origin_nao_vira_falha` | sem `origin`, sem `.forge/versao` | passou |
| Filtro na config do repositório recusa | brinquedo; `test_filtro_na_config_do_projeto_e_recusado` | também aberto pela subpasta | passou |
| Linha do modelo não vira causa de versão parada | `test_branch_do_modelo_que_nao_nasceu_nao_e_a_causa` | última linha do registro | passou |
| Pasta sem repositório sem falha | brinquedo; `test_pasta_sem_repositorio_segue_sem_registro_de_falha` | pasta solta | passou |

## Cenários e resultado real
Projetos de brinquedo sobre o mundo de teste de `tests/test_sempre_atual.py` (CLI dublada, git real), em três árvores: base `e7d5f2d2`, head anterior `bf6fa8b2` e head. Não abri sessão real do Claude: "abre" é a rodada terminar com rc 0 e o plugin atualizado, o que se viu em todos os cenários das três árvores.

| Cenário (escopo do usuário, salvo nota) | Base | Anterior | Head |
|---|---|---|---|
| comum pela raiz; link para a raiz (também escopo de projeto) | nasce | nasce | nasce |
| subpasta funda, com acento e espaço; link para subpasta | nasce | não (A1) | nasce |
| subpasta de worktree | nasce | não (A1) | nasce |
| plugin de projeto instalado na própria subpasta | nasce | não | nasce |
| plugin de projeto na raiz, aberto em subpasta ou em subpasta de worktree | não | não | não |
| pasta solta; repositório sem `.forge/versao` (subpasta, com filtro, sem `origin`); repositório aninhado sem `.forge` | não | não | não, sem falha |
| projeto sem `origin` com filtro (A3) | não | não, com falha | não, sem falha |
| aviso real do git pela config do usuário, `core.fsyncObjectFiles` (A2) | não | não, com falha | nasce |
| subpasta, filtro na config do projeto | nasce | não, sem registro | não, `define filtro` (previsto no PR) |
| subpasta de cópia com `.git` sem HEAD | não | não, sem registro | não, `o git não chega ao .git do projeto` |

Passos do A1 repetidos (linha da subpasta, escopo do usuário): no head a branch `forge/upgrade-0.47.2` é preparada. O plugin de projeto instalado na raiz e aberto em subpasta segue sem branch como na base: não é deste delta.

Não verificado: `forge-upgrade` à mão nos projetos recusados.

## Testes, vermelho e mutação
- `python3 -m unittest tests.test_sempre_atual.ConfereOProjeto tests.test_atualizar_grava_git_neutro.Buscar`: `Ran 15 tests`, `OK`.
- `python3 -m unittest tests.test_doutor`: `Ran 173 tests`, `OK`.
- `bin/forge-testes --vermelho bf6fa8b25d67f3da6ed82cb58fe9fd503135f795 --modulos test_sempre_atual,test_doutor`:

```
vermelho: base=bf6fa8b25d67 head=fb85981ea1ed módulos=test_sempre_atual,test_doutor (restrito por --modulos)
tests.test_doutor.VersaoParada.test_branch_do_modelo_que_nao_nasceu_nao_e_a_causa · H=ok · B=falha · prova (asserção)
tests.test_sempre_atual.ConfereOProjeto.test_aviso_do_git_nao_se_mistura_a_resposta · H=ok · B=falha · prova (asserção)
tests.test_sempre_atual.ConfereOProjeto.test_config_que_nao_se_le_e_recusada · H=ok · B=falha · prova (asserção)
tests.test_sempre_atual.ConfereOProjeto.test_filtro_na_config_do_projeto_e_recusado · H=ok · B=falha · prova (asserção)
tests.test_sempre_atual.ConfereOProjeto.test_git_roda_na_raiz_conferida · H=ok · B=falha · prova (asserção)
tests.test_sempre_atual.ConfereOProjeto.test_quem_nao_e_projeto_do_forge_com_origin_nao_vira_falha · H=ok · B=falha · prova (asserção)
tests.test_sempre_atual.ConfereOProjeto.test_subpasta_do_projeto_recebe_a_branch · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=356; prova (asserção)=7
rc=0
```

- `bin/forge-mutante --cobertura --base bf6fa8b2...` e `--base e7d5f2d2...`: todas as linhas de guarda mudadas saem `coberta`, rc=0.
- Mutação pelo CI do head (jobs "mutação (specs do diff)", merge do head na develop):

```
base=91917c8cd01416cb86b49a5623bd14e5f0d0a895 rev=90a496f7942221ca3f71908412634aae4f7e82e1
tests/mutantes/v049-abertura-confere-projeto.json: 8 de 8 morreu (forge_sempre_atual.py: 871, 874 (duas), 882, 884 (duas), 903, 910)
tests/mutantes/v049-abertura-confere-projeto-2.json: 8 de 8 morreu (forge_sempre_atual.py: 320, 864, 865, 902, 906, 907, 911; doutor.py: 234)
```
