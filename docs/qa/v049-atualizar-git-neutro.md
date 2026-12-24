---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-git-neutro
commit: fdac7917aed45387d55d1a25d7abb6935d79d00b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-24
---
# QA: v049 (PR 1724, uma leitura só confere mudanças não salvas)

Etapa E1.3898. Diff testado: `66bf0d274...fdac7917a`. Quem testa não é o autor.

- ci: fdac7917aed45387d55d1a25d7abb6935d79d00b verde

Conferido nos check-runs do próprio commit: suíte, verificações longas, instalação e as seis specs de mutação do diff com sucesso.

**afrouxamento real: não.** Nos casos sondados, o código novo para sempre que o anterior parava. Nas sondas sem filtro no projeto, a única diferença foi o `forge-upgrade` passar a parar também com arquivo novo quando a config do Git o esconde.

## Achados
- A1 (recomendado) bin/forge_versoes.py:515 · com filtro na config do próprio projeto, arquivo salvo mas com data mudada sai como não salvo no atualizar e no upgrade, sem a causa na mensagem. Rodar git status uma vez e repetir resolve. Reproduzido; a versão anterior não parava.
- A2 (recomendado) bin/forge-upgrade:167 · com status.showUntrackedFiles=no e arquivo novo, a parada nova é correta, mas a mensagem não lista o arquivo e o git status do usuário sai vazio. O atualizar lista. Reproduzido.

## Parecer
Aprovado, sem bloqueante. O primeiro achado é o mesmo caso do primeiro achado do review; aqui fica o contorno conferido (bug médio, vira cartão). O segundo é bug baixo, vira cartão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Projeto limpo segue como hoje | sonda 1; `test_upgrade_inteiro_so_commita_o_indice_e_para_na_copia_suja` | arquivo ignorado, `eol=crlf`, worktree ligada | passou |
| Projeto com mudança para, com mensagem que se entende | sonda 2; `tests.test_atualizar_tropecos` | modificado, no índice, novo com espaço no nome | passou, ressalva A2 |
| Projeto com submódulo para ou segue como hoje | sonda 3; `test_submodulo_sujo_continua_visto`, `test_ignore_do_submodulo_vale_como_no_git` | limpo, mudado, novo, ignorado, outro commit, não baixado, desfeito | passou |
| Git que não lê o estado não vira cópia limpa | `test_estado_ilegivel_para_o_atualizar_e_o_upgrade` | índice ilegível | passou |
| Filtro do usuário segue valendo | `test_filtro_do_usuario_segue_valendo` | arquivo guardado por filtro global | passou |
| Filtro do projeto não roda | `tests.test_atualizar_git_neutro` | filtro só na config do projeto | passou, ressalva A1 |

## Cenários e resultado real
Sonda em repositórios descartáveis, comparando a base `66bf0d274` com o head: a leitura do `forge atualizar` (função chamada direto) e o `forge-upgrade` inteiro (`--ate 0.0.1`).

| Cenário | Base | Head |
|---|---|---|
| limpo, com ou sem arquivo ignorado | segue | segue |
| modificado ou no índice | para | para |
| arquivo novo com `showUntrackedFiles=no` | atualizar para; upgrade segue | os dois param |
| submódulo limpo, com arquivo ignorado, não baixado, atualizado ou desfeito | segue | segue |
| submódulo com arquivo mudado, novo ou em outro commit | para, cita o caminho | igual |
| repositório solto dentro do projeto | para | para |
| filtro só na config do projeto, índice em dia | segue | segue |
| o mesmo, com a data do arquivo mudada | segue | para até um `git status` |

Mensagens de parada: o `forge atualizar` segue listando os arquivos e as saídas (salvar, pôr de lado, descartar); o `forge-upgrade` mantém "a cópia de trabalho não está limpa; commite ou guarde as mudanças antes".

Não exercitado: Git anterior ao 2.31 (a máquina tem o 2.53) e a atualização real da instalação.

## Testes rodados aqui
- `tests.test_atualizar_git_neutro`, `tests.test_atualizar_tropecos`, `tests.test_migracao_0_50_5`: 57 testes, OK.
- `tests.test_testes_tocados`, `tests.test_atualizar`: 369 testes, OK, 4 pulados pelo sandbox (no CI rodam).
- `tests.test_sempre_atual.ModeloComUpgradeDeVerdade`: 3 testes, OK.
- `bin/forge-mutante --cobertura --base 66bf0d274`: rc=0, sem linha de guarda sem mutante; as três isenções são de guardas que mudaram de arquivo. A mutação em si é a do CI.

Vermelho antes do verde (o head aqui difere do `commit:` só por pareceres):

```
vermelho: base=66bf0d2740f2 head=14ca3cf39c47 módulos=test_atualizar_git_neutro (restrito por --modulos)
tests.test_atualizar_git_neutro.Restaurar.test_devolve_so_o_que_estava_limpo · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=1; prova (API ausente)=14; prova (asserção)=7; prova (exceção)=1
```

O caso que passa na base guarda comportamento que já existia.
