---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-forge-init-link-2
commit: cce448f570de63b6360b082aba1dca2b688da619
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: v049, forge-init recusa destino e exclude perigosos (PR 1843, E1.4157)

- ci: cce448f570de63b6360b082aba1dca2b688da619 verde

Lido em `gh pr checks 1843`: concluídos e verdes no head, fora o check que espera o parecer; os de push na develop e a cobertura informativa saem pulados. A suíte não rodou na estação.

afrouxamento real: não. O diff só soma duas recusas antes da primeira gravação. O caminho do `exclude` passa a ser montado do `--git-common-dir`, e a gravação continua no mesmo arquivo (comum, worktree e subpasta exercitados). No teste, nenhuma asserção saiu.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Pasta pessoal recusada como destino | `test_pasta_pessoal_como_destino_e_recusada_por_qualquer_caminho` e cenário 2 | atalho, barra final, `..`, sem argumento | passou |
| Raiz do sistema recusada | `test_raiz_do_sistema_como_destino_e_recusada` e cenário 3 | `/`, `//`, atalho, sem `HOME` | passou |
| `exclude` por link recusado no `--sem-versionar` | `test_exclude_por_link_e_recusado_antes_de_mudar` e cenário 4 | link pendente, relativo, worktree, subpasta, `--forcar` | passou |
| Uso legítimo não barrado | `test_projeto_dentro_da_pasta_pessoal_instala`, `test_sem_home_no_ambiente_instala`, `test_sem_versionar_grava_no_exclude_do_repositorio_e_da_worktree`, `test_exclude_por_link_segue_aceito_quando_nada_e_gravado_nele` e cenário 1 | pasta comum e worktree | passou |

## Cenários e resultado real
Script em pasta descartável, com pasta pessoal falsa e foto do conteúdo (arquivos, pastas e links) antes e depois.

1. Legítimos, todos com rc=0: pasta comum, sem argumento, dentro da pasta pessoal, subpasta de repositório, atalho fora de repositório, sem `HOME`, `HOME` vazio, `HOME` apontando para o que não existe, `--sem-versionar` (comum, worktree, subpasta) e `exclude` por link sem a opção (o alvo do link ficou igual).
2. Pasta pessoal: rc=2, 0 itens novos e 0 mudados. Vale também com `--forcar --sem-versionar` numa pasta pessoal que é repositório, sem argumento, com `..`, com barra no fim de `HOME`, com `HOME` por atalho e com o destino por atalho.
3. Raiz: rc=2 e a mensagem da recusa, com `/`, `//`, atalho para `/` e sem `HOME`. Usei stack inexistente para que nada pudesse ser gravado na raiz.
4. `--sem-versionar` com `exclude` por link: rc=2, 0 itens novos e 0 mudados, o alvo fora do projeto intacto, e a mensagem nomeia o arquivo e diz o que fazer.
5. `--sem-versionar` fora de git: rc=2 com a mensagem que já existia.
6. Comparação com a base `899c03fe`: ali a pasta pessoal era aceita (rc=0, 39 criados), inclusive por atalho, e o `--sem-versionar` gravava no alvo do link fora do projeto (comum e worktree). Os dois defeitos foram reproduzidos e estão fechados no head.

Limite, sem achado: sem `HOME` (ou vazio) só a raiz é recusada; é o comportamento da base e está declarado no corpo do PR como o que continua igual.

## Vermelho antes do verde
`bin/forge-testes --vermelho 899c03fe04a756b113aa6693b7a466869828af98 --modulos test_forge_init_destino`, saída 0 (linhas dos testes que provam, copiadas da saída):

```text
vermelho: base=899c03fe04a7 head=cce448f570de módulos=test_forge_init_destino (restrito por --modulos)
revertidos à base: bin/forge-init, changelog.d/v049-forge-init-link-2.md
mantidos no HEAD: tests/mutantes/v049-forge-init-link-2.json, tests/test_forge_init_destino.py
tests.test_forge_init_destino.ForgeInitDestino.test_exclude_por_link_e_recusado_antes_de_mudar · H=ok · B=falha · prova (asserção)
tests.test_forge_init_destino.ForgeInitDestino.test_pasta_pessoal_como_destino_e_recusada_por_qualquer_caminho · H=ok · B=falha · prova (asserção)
tests.test_forge_init_destino.ForgeInitDestino.test_raiz_do_sistema_como_destino_e_recusada · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=12; prova (asserção)=3
```

Os 15 testes do módulo saíram `H=ok`. Os 12 que passam na base guardam o que não podia mudar.

## Mutação
Rodada do CI (job `mutação (specs do diff)`, id 161232024244), sobre `tests/mutantes/v049-forge-init-link-2.json`; não repeti na estação. Os sete declarados morreram, sem sobrevivente nem "sem veredito". Um deles, o do `--git-common-dir` na worktree, morreu por erro do teste declarado, com o controle verde.

Conferido à mão contra o diff: a condição da pasta pessoal e da raiz, o padrão de `HOME` ausente, as duas saídas com código 2, a condição do link e a montagem do caminho do `exclude` têm mutante. Nenhuma linha de guarda mudada ficou sem.
