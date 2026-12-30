---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-config-e-nome
commit: 755ce9a505b0bb4a9613860ac07a82ca5791e839
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052 E900.919, a config do principal e o nome da pasta na limpeza de cópias (PR 1984)

Aprovado, sem achado. Com a config do repositório principal ligando o `extensions.worktreeConfig` numa grafia que não seja `true`, a develop apagava a worktree e o head a mantém. O caminho comum sai igual, byte a byte.

- ci: 755ce9a505b0bb4a9613860ac07a82ca5791e839 verde

Check-runs do sha, lidos uma vez: concluídos com sucesso ou pulados, incluídas as 10 partes da suíte, a catraca e a mutação da spec deste diff; só `bateria (espera parecer)` pendente.

afrouxamento real: não. A mudança na decisão deixa mais cópias ficando. Há uma única entrada, montada de propósito, em que a develop mantinha e o head não mantém: o valor de outra chave com uma quebra de linha seguida do texto `extensions.worktreeconfig=true`. O git não liga o worktreeConfig nesse caso (conferido), então a develop mantinha por engano de leitura e nenhuma proteção se perde. O escape dos caracteres de controle muda só o que se imprime.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: o worktreeConfig vale como o git o lê | sonda lado a lado (95 configs); `test_worktreeconfig_vale_como_o_git_le` | ligado, desligado, sem valor, vazio, repetido, inválido | passou |
| CA-2: nenhuma cópia que hoje fica passa a ser apagada | sonda lado a lado; `varrer --apagar` em worktrees descartáveis | include, includeIf, config que não se lê | passou, com a ressalva da linha `afrouxamento real:` |
| CA-3: cada pasta ocupa uma linha só | 3 testes `test_nome_da_pasta_*` e `test_caminho_comum_*`; varredura de todos os codepoints | controles, separadores de linha, troca de direção | passou |
| CA-4: o caminho comum sai igual | `varrer --seco` e `limpar --seco`, develop e head no mesmo mundo | espaço, aspas, acento, barra invertida, emoji | passou |

## Cenários e resultado real
Tudo em repositórios e pastas temporários, com git 2.53.0. Nenhuma cópia de verdade passou por `limpar` nem por `varrer --apagar`.

**Decisão sobre a config, 95 casos.** Head e develop coincidem em 46. Em 48, a develop confiava e o head não confia: grafias de ligado (`yes`, `on`, `1`, `2`, `-1`, `0x1`, `1k`, chave sem valor, maiúsculas), valores que o git recusa e chaves repetidas com pelo menos um valor ligado ou inválido. Em 1, o inverso (linha `afrouxamento real:`). O git ligava o worktreeConfig e a develop confiava em 23 casos; no head, em nenhum.

**`varrer --apagar` em worktree descartável, uma por grafia e por lado:**

| valor | develop | head |
|---|---|---|
| `true`, `TRUE` | fica | fica |
| `yes`, `on`, `1`, `2`, chave sem valor | apagada | fica |
| `false`, `no`, `off`, `0`, vazio, chave ausente | apagada | apagada |

Valor inválido (`talvez`): develop e head recusam antes, porque o git não lê o repositório principal.

**Saída comum.** `varrer --seco` (6 linhas), `limpar --seco` que sairia e que fica: código de saída, stdout e stderr iguais nos dois lados.

**Uma linha por pasta.** Nenhum codepoint, depois do escape, ainda parte a linha; os 76 alterados saem como no `repr` e os demais não mudam. As linhas das sobras do `.lixo`, fora do diff, já saem com o nome em `repr`.

## Vermelho antes do verde
`bin/forge-testes --vermelho d8b7d1c03961632f829477df3e4ba6ae86518a5c --modulos test_forge_copia_varrer`, rc=0, rodado como root:

```
vermelho: base=d8b7d1c03961 head=755ce9a505b0 módulos=test_forge_copia_varrer (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-config-e-nome.md
mantidos no HEAD: tests/mutantes/v052-copia-config-e-nome.json, tests/test_forge_copia_varrer.py
tests.test_forge_copia_varrer.Apagar.test_nome_da_pasta_nao_forja_linha_na_recusa · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_varrer.Apagar.test_nome_da_pasta_nao_forja_linha_no_limpar · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_varrer.Apagar.test_principal_com_worktreeconfig_yes_nao_remove_worktree · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_varrer.Apagar.test_worktreeconfig_vale_como_o_git_le · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=136; prova (asserção)=4
```

## Mutação
A rodada é a do CI, concluída com sucesso: `mutação (specs do diff) (tests/mutantes/v052-copia-config-e-nome.json)`. Localmente, só a cobertura (`bin/forge-mutante --cobertura --base d8b7d1c03961632f829477df3e4ba6ae86518a5c`, rc=0): as duas linhas de condição mudadas, `bin/forge-copia:2341` e `:2343`, têm mutante declarado, e a spec também cobre cada ponto de escape.
