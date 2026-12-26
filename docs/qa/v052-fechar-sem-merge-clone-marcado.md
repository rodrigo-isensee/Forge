---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-sem-merge-clone-marcado
commit: 4a8124e89c9f1f9eb01f67826fa448f8f2aa4fd9
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-26
---
# QA: v052 (PR 1819, limpeza sem merge de clone marcado)

Reprovado. Com só a marca no índice, o comando sugerido aponta o arquivo marcado. Com marca e mais arquivo novo ou no stage, o comando sugerido esconde o que antes aparecia.

- ci: 4a8124e89c9f1f9eb01f67826fa448f8f2aa4fd9 verde

Check-runs do sha lidos por `gh api`: todos concluídos com sucesso, fora os pulados de push na develop.

## Achados

- A1 (bloqueante) bin/forge-fechar:1367 · Clone com marca e arquivo novo (ou no stage): sai só `ls-files -v`, que não lista o novo; na base o status o mostrava. Quem confere e apaga perde o arquivo. Imprimir as duas leituras e testar o caso misto.
- A2 (bloqueante) bin/forge-fechar:1362 · O `continue` é linha de guarda mudada sem mutante declarado. Sem ele, o teste do clone limpo cai (conferido à mão); falta declarar o mutante na spec do pedido.
- A3 (recomendado) bin/forge-fechar:1365 · Anterior ao PR: clone só com arquivo ignorado fica, e o status sugerido (sem `--ignored`) sai limpo. Mesma classe de perda; o caminho com merge já usa `--ignored`.

## Critério → teste → resultado
| Critério (E900.503 e PR) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Clone com marca: o sugerido mostra a mudança escondida | sonda skip-worktree, assume-unchanged, worktree ligada | os dois bits; clone e worktree | passou: sai o arquivo com `S` ou `h` (o nome, não o conteúdo) |
| Clone sem marca: igual a antes | sonda limpo e modificado | sem marca | passou: o limpo é apagado; o modificado sai com o status |
| Índice ilegível | sonda com o índice truncado | erro de leitura | passou: o sugerido falha com `index file smaller than expected`, como na base |
| Arquivo novo | sonda arquivo novo | sem marca | passou: `?? novo` |
| Arquivo novo ou no stage em clone marcado | sonda mista, no head e na base | marca e mudança visível | falhou (A1) |
| Só arquivo ignorado | sonda ignorado | ignorado | falhou, anterior ao PR (A3) |

## Cenários e resultado real
Só cópias de brinquedo, com HOME temporário e `gh` falso; a limpeza não rodou sobre cópia real.

Caso misto (clone com `skip-worktree` em `a` e o arquivo `novo`):

```
base 001483881: ... -C <clone> status --short --branch --ignore-submodules=dirty
                ## melhoria/x...origin/melhoria/x
                ?? novo
head 4a8124e89: ... -C <clone> ls-files -v
                H .claude-plugin/plugin.json
                S a
                H b
```

Nos dois, o `forge-copia` recusa com "tem mudança ou arquivo novo (ou ignorado)", sem citar a marca. Com `assume-unchanged` e arquivo no stage, o mesmo: o `ls-files -v` lista o novo como `H`, sem distinção.

Correção sugerida (dono: autor do PR): no ramo da marca, imprimir o `status_sugerido` e também a conferência `ls-files -v`. Por leitura, o caminho com merge (`limpar_clones`) tem o inverso, anterior ao PR: com mudança visível, sai o status e a marca não aparece.

## Vermelho antes do verde
```
vermelho: base=001483881105 head=4a8124e89c9f módulos=test_fechar_sem_merge_marcado (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-sem-merge-clone-marcado.md
test_assume_unchanged_em_pasta_com_espaco_sai_com_o_ls_files · H=ok · B=falha · prova (asserção)
test_cada_clone_e_julgado_pelo_indice_dele · H=ok · B=falha · prova (asserção)
test_clone_sujo_comum_segue_com_o_status · H=ok · B=ok · não prova (passa na base)
test_skip_worktree_sai_com_o_ls_files · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=3
```

## Mutação
A do CI no mesmo sha: os dois check-runs `mutação (specs do diff)` com sucesso (`tests/mutantes/v052-fechar-sem-merge-clone-marcado.json` e `tests/mutantes/v052-fechar-comando-sugerido-protegido.json`). `forge-mutante --cobertura --base 001483881` não aponta linha descoberta; A2 vem da leitura do diff. A suíte não rodou localmente.
