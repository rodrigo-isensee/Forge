---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-conflito-nome
commit: 4e1a5d12a803651bf780a135d9cf052211841dfb
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: v052, conflito com nome fora do comum no `forge atualizar` (E900.500, PR 1818)

**Aprovado.** No uso, o `forge atualizar` não quebra mais e mostra o nome legível. Nenhum defeito encontrado no diff `001483881105502a589496723c1070a5a1880660...4e1a5d12a803651bf780a135d9cf052211841dfb`.

- ci: 4e1a5d12a803651bf780a135d9cf052211841dfb verde

Lido pelos check-runs do sha: suíte nas 10 partes, instalação, verificações longas, teto de pulados, catraca e mutação das duas specs com sucesso. O `bateria (suíte verde, falta parecer)` estava na fila, à espera dos pareceres.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Acento em conflito não quebra e sai legível | `test_acento_sai_como_e`; uso CT-01 | nome com acento e espaço | passou |
| Byte inválido em conflito não quebra e sai escapado | `test_byte_invalido_sem_quote_path_nao_estoura`; uso CT-02, CT-03 e CT-07 | byte fora do UTF-8, `core.quotePath` falso e padrão | passou |
| Marca de direção sai escapada | `test_marca_de_direcao_sai_escapada`; uso CT-04 | formato invisível | passou |
| Conflito só em `.forge/versao` segue perguntando | `test_so_o_arquivo_de_versao_segue_perguntando`; uso CT-05, CT-06 e CT-08 | resposta sim e não | passou |
| Falha ao ler a lista desfaz a mesclagem | `test_falha_na_leitura_da_lista_desfaz_a_mesclagem` | erro do git | passou |
| Quebra de linha e espaço nas pontas | uso CT-09 | caractere de controle | passou |

## Uso num projeto de brinquedo
Comando `forge atualizar` inteiro, em terminal simulado, sobre o projeto de brinquedo de `tests/test_atualizar.py` (remoto local, `claude` falso, HOME temporário). O nome fora do comum está num commit não enviado da develop local, e outro conteúdo com o mesmo nome chega à develop remota no meio da atualização. A mesma sonda rodou no head e na base.

| Cenário | Base | Head | Estado do projeto no head |
|---|---|---|---|
| CT-01 acento | nome em octal | `relatório ç.txt` | A |
| CT-02 byte inválido, `quotePath` falso | `UnicodeDecodeError` | `ruim\xff.txt` | A |
| CT-03 byte inválido, `quotePath` padrão | `UnicodeDecodeError`, mesclagem aberta | `ruim\xff.txt` | A |
| CT-04 marca de direção, `quotePath` falso | marca crua no terminal | `dir\u202eitxt.txt` | A |
| CT-05 só `.forge/versao`, sim | resolvido | resolvido | B |
| CT-06 só `.forge/versao`, não | desfeito | desfeito | A |
| CT-07 byte inválido e aceita voltar | `UnicodeDecodeError` | escapado, voltou | C |
| CT-08 `.forge/versao` em conflito, develop traz nome inválido | resolvido | resolvido, `novo\xff.txt` listado | B |
| CT-09 quebra de linha e espaço nas pontas | nome entre aspas, escapado pelo git | ` ponta `, `a\u000ab.txt` | A |

- **A (conflito desfeito):** saída 1; branch `forge/upgrade-9.9.0`, com a atualização commitada e sem a develop nova; árvore limpa, sem `MERGE_HEAD`; o plugin continua na versão nova; nada enviado. A pessoa recebe a oferta de voltar e, se recusa, o comando `forge voltar-versao`.
- **B (concluído):** saída 0; branch do upgrade com a develop dentro e `.forge/versao` na versão nova; árvore limpa; nada enviado.
- **C (voltou):** saída 1; branch `main`, `.forge/versao` e plugin na versão anterior; a branch do upgrade fica guardada.

Carga da sonda no head (`cpu.stat` do cgroup; 4 CPUs; `cpu.pressure` não existe aqui): início `usage_usec 61362321510`, `throttled_usec 23632934814`; fim `usage_usec 61478701415`, `throttled_usec 23687031626`. Os 9 cenários terminaram em 28,8 s.

## Testes tocados pelo diff
`python3 -m unittest tests.test_atualizar_conflito_nome tests.test_atualizar_nome_na_recusa tests.test_atualizar.AtualizarComDevelopQueAvancou`: `Ran 29 tests in 52.996s`, `OK`.

## Vermelho antes do verde
`forge-testes --vermelho 001483881105502a589496723c1070a5a1880660 --modulos test_atualizar_conflito_nome` (o `head` abaixo difere do `commit:` só pelo parecer de review):

```
vermelho: base=001483881105 head=0d0d44838a08 módulos=test_atualizar_conflito_nome (restrito por --modulos)
revertidos à base: bin/forge-atualizar, changelog.d/v052-atualizar-conflito-nome.md, docs/reviews/v052-atualizar-conflito-nome.md
tests.test_atualizar_conflito_nome.Conflito.test_acento_sai_como_e · H=ok · B=falha · prova (asserção)
tests.test_atualizar_conflito_nome.Conflito.test_byte_invalido_sem_quote_path_nao_estoura · H=ok · B=erro · prova (exceção)
tests.test_atualizar_conflito_nome.Conflito.test_falha_na_leitura_da_lista_desfaz_a_mesclagem · H=ok · B=falha · prova (asserção)
tests.test_atualizar_conflito_nome.Conflito.test_marca_de_direcao_sai_escapada · H=ok · B=falha · prova (asserção)
tests.test_atualizar_conflito_nome.Conflito.test_so_o_arquivo_de_versao_segue_perguntando · H=ok · B=ok · não prova (passa na base)
```

O último guarda comportamento que já existia, por isso passa na base.

## Mutação (CI do `commit:`)
Logs dos jobs de mutação do diff, `base=001483881105502a589496723c1070a5a1880660`:

- `tests/mutantes/v052-atualizar-conflito-nome.json`: 6 de 6 mortos, nas linhas 317, 353, 354, 356 (duas guardas) e 379 de `bin/forge-atualizar`.
- `tests/mutantes/v052-atualizar-nome-com-controle.json`: 8 de 8 mortos, nas linhas 67, 81, 89, 288, 290 (duas guardas), 295 e 297.

`forge-mutante --cobertura --base 001483881105502a589496723c1070a5a1880660`: as linhas 317, 354, 356 e 379 saem como cobertas, e nenhuma condição mudada sai sem mutante. A troca para `-z` e a decodificação tolerante têm mutante próprio (linhas 353 e 356).
