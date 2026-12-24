---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-regerar-ve-git-hooks
commit: 7409645ae384503351df8507bc27f327135d1c54
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, etapa E1.3451 (PR 1680, `forge-testes --regerar` vê hooks e config do git)

- ci: 7409645ae384503351df8507bc27f327135d1c54 verde

Lido em `gh pr checks 1680`: 24 verdes, 5 pulados (os de push na develop e a cobertura informativa), 1 pendente (`bateria (espera parecer)`).

Afrouxamento real: não. O diff só acrescenta recusa (saída 2) e testes; nenhum teste, regra, hook ou `tests/config.json` foi retirado ou abrandado.

## Achados
- A1 (recomendado) bin/forge-testes:1428 · com o `.git/hooks` sendo ele mesmo um link, hook criado ou alterado através dele sai 0 (reproduzido). Limite dito no PR e travado por teste, mas fora do texto de ajuda: seguir o link só na raiz, ou avisar na ajuda.

## Teste de negócio dos achados
A1 exige que a pessoa já tenha trocado `hooks/` por um link; não é caso de negócio.

## Critério → teste → resultado
| Critério (E1.3446) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| hook criado sai 2 | `Regerar.test_escrita_nos_hooks_ou_no_config_do_git_sai_2`; ataque `cria` | subpasta, nome não UTF-8 | passou |
| hook alterado ou apagado sai 2 | idem; `altera`, `apaga`, `apaga-pasta-hooks` | pasta inteira removida | passou |
| bit de execução mudado sai 2 | idem; `bit-execucao` | só o modo, conteúdo igual | passou |
| `config` alterado sai 2 | idem; `config`, `config-worktree-git` | mesmo valor regravado não acusa | passou |
| vale em worktree | `Regerar.test_escrita_no_git_comum_a_partir_de_worktree_sai_2`; `cria-worktree` | diretório comum | passou |
| só a lista fechada sai 0 | `so-lista-fechada`, `so-lista-fechada-worktree` | sem falso positivo | passou |
| link nos hooks não é seguido | `Regerar.test_link_nos_hooks_do_git_nao_e_seguido`; `hooks-e-link-escreve-dentro` | link na raiz (A1) | passou, com o limite de A1 |

## Cenários à mão (repositórios temporários do QA, fora desta cópia e da raiz)
Gerador de brinquedo que faz cada escrita; a ferramenta é o `bin/forge-testes` do head.

```
so-lista-fechada rc=0 · so-lista-fechada-worktree rc=0 · nao-escreve-nada rc=0
cria rc=2 (hooks/novo) · altera rc=2 · apaga rc=2 · bit-execucao rc=2 (hooks/modo)
config (core.hooksPath) rc=2 · config-mesmo-valor rc=0
cria-worktree rc=2 · config-worktree-git rc=2 (o config do repositório principal)
apaga-pasta-hooks rc=2 · hooks-vira-link-igual rc=2 · nome-nao-utf8 rc=2
vermelho-e-hook rc=2 · vermelho-sem-hook rc=1
hooks-e-link-escreve-dentro rc=0 (A1)
config.worktree rc=0 · info/attributes rc=0 (fora do escopo, dito no PR)
```

Não rodado: arquivo de hook ilegível de verdade (a máquina roda como root); vale o teste com `scandir` simulado.

## Vermelho antes do verde
`bin/forge-testes --vermelho 4a1ecb57 --modulos test_testes_tocados.Regerar`, rc=0:

```
vermelho: base=4a1ecb57dcc7 head=7409645ae384 módulos=test_testes_tocados.Regerar (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-regerar-ve-git-hooks.md
Regerar.test_escrita_no_git_comum_a_partir_de_worktree_sai_2 · H=ok · B=falha · prova (asserção)
Regerar.test_escrita_nos_hooks_ou_no_config_do_git_sai_2 · H=ok · B=falha · prova (asserção)
Regerar.test_link_nos_hooks_do_git_nao_e_seguido · H=ok · B=falha · prova (asserção)
Regerar.test_pasta_de_hooks_ilegivel_sai_2 · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=18; prova (API ausente)=1; prova (asserção)=3
```

`test_fifo_nos_hooks_do_git_nao_trava` passa na base por ser guarda de não regressão; quem o prova é o mutante da leitura de fifo (`bin/forge-testes:1432`).

## Mutação (CI do head, specs `tests/mutantes/v049-regerar-ve-git-hooks.json` e `-2.json`)
10 mutantes, 10 mortos, nenhum sobrevivente. Base do job: `c2333d47b80e6410f818656e388bf4daf7c0ff22` (a develop no merge do PR).

```
spec 1: morreram os 8, nas guardas de bin/forge-testes:1423, 1426, 1428, 1430, 1432 (com erro do teste sob o mutante), 1434 e 1436
spec 2: morreram os 2, em bin/forge-testes:1455 e 1424
```

`bin/forge-mutante --cobertura --base 4a1ecb57` no head, rc=0: as condições mudadas (1424, 1426, 1430, 1432, 1434) saem `coberta`.

## Acessibilidade e permissões
Não se aplica: ferramenta de linha de comando, sem tela nem papel de usuário.
