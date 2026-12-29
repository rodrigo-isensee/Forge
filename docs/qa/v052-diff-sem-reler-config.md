---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-diff-sem-reler-config
commit: 5c01ebba7acf5275cf435b6d7b1e7695c333c857
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, comparação de commits sem as chaves de diff do usuário (E900.606, PR 1928, volta 1)

Aprovado, para o PR inteiro neste head. Nas quatro leituras (lista de arquivos, status, contagem de linhas e validade do parecer), só um commit vale como ref, e o ignore do submódulo não muda a comparação. As chaves `diff.ignoreSubmodules`, `diff.algorithm`, `diff.orderFile` e `diff.relative` seguem sem mudar a resposta.

- ci: 5c01ebba7acf5275cf435b6d7b1e7695c333c857 verde

CI lido por `gh pr checks 1928`: concluídos, com sucesso ou pulados; `bateria (espera parecer)` espera o parecer e `catraca (espera rótulo)`, o rótulo.

afrouxamento real: não. Contra o head aprovado antes (`281451ee6`) e contra a base (`7c686d06b`), as respostas para um commit são iguais, e o que mudou só recusa mais ou conta mais: intervalo, árvore e `--` passam a ser recusados, e a troca de commit de um submódulo com `ignore = all` passa a contar. Os mutantes trocados nas specs acompanham a forma nova da chamada; a mutação do CI passou nas duas. O rótulo que a catraca pede vem de a entrega mudar `bin/forge-check`, que é um controle.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só um commit vale como ref (E900.606) | `test_so_um_commit_vale_como_ref` e sonda | intervalo, `x^!`, `x^@`, `--`, árvore, opção, nome de arquivo | passou |
| O ignore do submódulo não muda a comparação (E900.606) | `test_ignore_do_submodulo_*`, `test_submodulo_apagado_com_ignore_segue_apagado` e sonda | `.gitconfig`, `.git/config`, `.gitmodules`; submódulo mudado e apagado | passou |
| Os testes novos caem na versão anterior à volta (E900.606) | vermelho antes do verde | código de `281451ee6` | passou |
| As chaves de diff do usuário não mudam a resposta | `SemAConfigDoUsuario` | config do usuário; raiz e subpasta | passou |
| Mesma resposta de antes para um commit | `MesmaResposta` e sonda | vazio, renomeado, binário, link, modo, várias bases comuns | passou |
| Falha do git nunca vira diferença vazia | `FalhaNuncaViraVazio` e `test_entrega_git_falha` | ref ausente, sem base comum | passou |

## Cenários e resultado real

### Sonda
Repositório temporário com pasta do usuário própria e sem config de sistema, com um submódulo; o `bin/` da base e o do head aprovado antes ao lado do head novo (git 2.53.0).

| Forma da ref | Head novo |
|---|---|
| branch, `HEAD`, sha inteiro e curto, ref completa, tag anotada, `x@{0}`, `x^0`, `x~1`, `x^`, `x^{/texto}`, `@` | lida como o commit que nomeia |
| `a..b`, `a...b`, `x..`, `..x`, `x^!`, `x^@`, `x^-`, `x^-1`, `--` | recusada nas quatro leituras |
| sha de árvore, `x^{tree}`, `HEAD^{tree}`, tag de árvore, `x:arquivo` | recusada nas quatro leituras |
| opção, nome de arquivo, ref ausente, texto com espaço ou quebra de linha, `:/texto` | recusada nas quatro leituras |

Submódulo: com `ignore` em `all`, `dirty`, `untracked` e `none`, gravado no `.gitconfig`, no `.gitmodules`, no `.git/config` e por `diff.ignoreSubmodules`, o head novo responde igual ao caso sem config.

### Testes
`python3 -m unittest tests.test_diff_entre_commits tests.test_entrega_git_falha`: 52 testes, OK. A suíte é a do CI.

## Vermelho antes do verde

`bin/forge-testes --vermelho 281451ee6bdcea4662baedff70463ca174b14846 --modulos test_diff_entre_commits,test_entrega_git_falha`

```
vermelho: base=281451ee6bdc head=5c01ebba7acf módulos=test_diff_entre_commits,test_entrega_git_falha (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-diff-sem-reler-config.md
tests.test_diff_entre_commits.FalhaNuncaViraVazio.test_so_um_commit_vale_como_ref · H=ok · B=falha · prova (asserção)
tests.test_diff_entre_commits.SemAConfigDoUsuario.test_ignore_do_submodulo_no_gitconfig · H=ok · B=falha · prova (asserção)
tests.test_diff_entre_commits.SemAConfigDoUsuario.test_ignore_do_submodulo_no_gitmodules · H=ok · B=falha · prova (asserção)
tests.test_diff_entre_commits.SemAConfigDoUsuario.test_submodulo_apagado_com_ignore_segue_apagado · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=48; prova (asserção)=4
```

São os quatro testes novos da volta; nenhum teste cai no head.

## Mutantes

`bin/forge-mutante --cobertura --base <sha>`, sobre `281451ee6` e sobre a base `7c686d06b`: as condições novas saem `coberta` (`bin/forge-check`, 1136 e 2912). As demais linhas mudadas, que são chamadas do git, têm mutante em uma das duas specs. A rodada é a do CI deste commit: os dois checks `mutação (specs do diff)` concluíram com sucesso; não rodei mutantes aqui.
