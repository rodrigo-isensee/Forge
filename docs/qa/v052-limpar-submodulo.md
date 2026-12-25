---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-submodulo
commit: 68dbd6be5fcf735611fe2e10e46d078715824d16
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052, limpeza que guarda a cópia com submódulo (E900.206, PR 1764)

**Aprovado.** A cópia com submódulo no índice fica, a limpa sem submódulo segue saindo, e as três linhas de guarda têm mutante declarado. O achado é de mensagem.

**Afrouxamento real: não.** Contra a develop `6f4aec9951e982d312a8a2ec26bcead26eb21f50`, a `sujeira` só ganha dois motivos para a cópia ficar; nenhum motivo anterior saiu.

- ci: 68dbd6be5fcf735611fe2e10e46d078715824d16 verde

## Achados
- A1 (recomendado) bin/forge-copia:1195 · soma ao A1 do review: cópia de item ainda em andamento (PR aberto) também recebe "apague à mão", pois esta recusa vem antes da do fim do item. Sugestão: dizer que o item pode estar aberto e a quem pedir a conferência, para quem não programa.

## Respostas
1. **Cópia com submódulo fica?** Sim, clone e worktree, no `limpar`, no `varrer --seco` e no `varrer --apagar`: com trabalho dentro, sem trabalho, sem o submódulo inicializado. Com mudança que o `git status` mostra, fica pelo motivo de mudança, que já existia.
2. **A limpa sem submódulo segue saindo?** Sim, clone e worktree.
3. **A recusa diz o que fazer?** Diz o motivo com clareza; o próximo passo é curto (A1 do review) e falta o aviso do A1 acima.
4. **Cada guarda tem mutante?** Sim: `bin/forge-copia:1189`, `:1191` e `:1193`, em `tests/mutantes/v052-limpar-submodulo.json`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| gitlink no índice segura a cópia | `Submodulo`, três casos de trabalho dentro; sondas sem trabalho e sem inicializar | com e sem conteúdo | passou |
| leitura do índice que falha segura a cópia | `Submodulo.test_ls_files_stage_que_falha_fica` | erro da leitura | passou |
| sem submódulo a cópia sai | `Submodulo.test_sem_submodulo_o_nome_que_imita_o_gitlink_sai`; sonda | nome com quebra de linha | passou |
| a recusa diz o que fazer | sonda com PR aberto | item em andamento | passou com ressalva (A1) |
| marca no índice mantém o motivo | `MarcaNoIndice` | ordem das recusas | passou |

## Cenários e resultado real
Sondas em repositórios de brinquedo temporários, com os ajudantes de `tests/test_forge_copia_varrer.py`: 8 casos.

| Cenário (clone e worktree, salvo indicação) | `limpar` | `varrer` |
|---|---|---|
| submódulo não inicializado | fica (rc 2) | fica |
| submódulo inicializado sem trabalho | fica (rc 2) | fica |
| mudança visível dentro do submódulo | fica, motivo de mudança | fica |
| pasta do submódulo apagada | fica, motivo de mudança | fica |
| sem submódulo | sai pelo `--apagar` | `--seco` diz `sairia` |
| `--enviadas`, sem `gh` utilizável | fica (rc 2) | `--seco` diz fica; `--apagar` aborta sem apagar |
| item com PR aberto (só clone) | fica, mensagem do A1 | não rodado |

## Vermelho antes do verde
`bin/forge-testes --vermelho 6f4aec9951e982d312a8a2ec26bcead26eb21f50 --modulos test_forge_copia_varrer`, saída 0 (trecho):

```
Submodulo.test_c11_bit_dentro_do_submodulo_fica · H=ok · B=falha · prova (asserção)
Submodulo.test_c12_submodulo_com_ignore_all_fica · H=ok · B=falha · prova (asserção)
Submodulo.test_c13_commit_so_local_no_submodulo_fica · H=ok · B=falha · prova (asserção)
Submodulo.test_ls_files_stage_que_falha_fica · H=ok · B=falha · prova (asserção)
Submodulo.test_sem_submodulo_o_nome_que_imita_o_gitlink_sai · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=103; prova (asserção)=4
base=6f4aec9951e982d312a8a2ec26bcead26eb21f50 mb=6f4aec9951e982d312a8a2ec26bcead26eb21f50 rev=bd94bb8411f28e79655c55d642b4a17a7ca17366
```

O `rev` difere do `commit:` só por pareceres em `docs/reviews/` e `docs/security/`. O quinto teste guarda o que já valia, por isso passa na base.

## Mutação e CI
- `bin/forge-mutante --cobertura --base 6f4aec9951e982d312a8a2ec26bcead26eb21f50`: três condições, três cobertas.
- Os mutantes não rodaram aqui: o job `mutação (specs do diff)` da spec passou no CI.
- CI do `commit:`: run 51807729212 com sucesso. No head `bd94bb841`, run 51811148614 com sucesso.
