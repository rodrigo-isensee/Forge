# Bug: no --entregues o gitlink posto entre o ls-files e o status roda o filtro do submódulo fora do sandbox

- Status: corrigido no head 59165572 (teste Entregues.test_gitlink_entre_ls_files_e_status_nao_roda_o_filtro, vermelho na base e verde no head).
- Severidade: alta (código da cópia, que o agente escreve, roda com o HOME do dono, fora do sandbox; exige a corrida e um agente sob injeção; não há perda de dados).
- Responsável sugerido: o autor da entrega (`bin/forge-copia`, função `sujeira`, linha 598).
- Ambiente: head b7217afc24a664f6ca744a600c53af38d3a02efd, `varrer --apagar --entregues`, cópia com repositório embutido que tem `filter.x.clean` na config e `info/attributes` com `* filter=x`.
- Passos: na classe `Entregues`, com a cópia `c1` na fila e o `sub/a.txt` com mtime adiantado, trocar `ler` por um gancho que, logo depois do `ls-files --stage` do `conferida`, roda `git add sub` na cópia; rodar o modo.
- Esperado: a cópia fica e o filtro do submódulo não roda (arquivo MARCA não nasce).
- Obtido: MARCA criada. O `avaliar` do `--entregues` chama `conferida(..., rede=None, ...)`, e o `status` da sombra sai sem `--ignore-submodules=all` (só com `rede`); o gitlink entrou depois do `ls-files`, e o `status` desce ao submódulo e roda o filtro.
- Evidência: teste temporário (não commitado) `Entregues.test_s5_gitlink_entre_ls_files_e_status` falha no head: `AssertionError: True is not false : S5: o filtro do submodulo rodou`. Correção sugerida pela segurança: `--ignore-submodules=all` sempre que o git é a sombra; o gitlink posto depois segue segurando a cópia pelo `ls-files` do `conferida` do `remover`.
