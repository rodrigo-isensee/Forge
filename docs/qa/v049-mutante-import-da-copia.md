---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-import-da-copia
commit: 3b0983b3bb2c070d9910f174700bd6355cf72f95
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v049, E1.4256 (PR 1899, forge-mutante importa a bin/ da cópia)

Aprovado. O teste rodado pelo executor lê o módulo de `bin/` da cópia mutada, ou o import falha e o controle sai vermelho.

- ci: 3b0983b3bb2c070d9910f174700bd6355cf72f95 verde

Lido em `gh pr checks 1899`: tudo concluído e verde, fora o que espera o parecer.

afrouxamento real: nenhum. A mudança só tira do `sys.path` do executor a pasta do script original. Nenhum veredito, prazo ou guarda muda; o import que antes achava o código sem a troca agora acha o da cópia ou deixa o controle vermelho (saída 2), que é mais estrito.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Módulo importado por nome vem da cópia | `test_modulo_de_bin_vem_da_copia_mutada` | `bin/` original posta no fim do caminho pelo próprio teste | passou |
| Módulo ausente falha à vista | `test_sem_a_bin_da_copia_no_caminho_o_import_falha_a_vista` | teste sem a `bin/` da cópia no caminho | passou (controle vermelho, saída 2) |
| Link no `PYTHONPATH` | `test_bin_original_por_link_no_pythonpath_tambem_sai` | a mesma pasta por outro nome | passou |

Os testes estão em `tests/test_mutante_import_da_copia.py`: 3 rodados, 3 `ok`.

## Vermelho antes do verde
`bin/forge-testes --vermelho cdbcebd4d5a2f3930e351778a8f5d64f21c33972 --modulos test_mutante_import_da_copia`, rc=0:

```
vermelho: base=cdbcebd4d5a2 head=3b0983b3bb2c módulos=test_mutante_import_da_copia (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-mutante-import-da-copia.md
mantidos no HEAD: tests/mutantes/v049-mutante-import-da-copia.json, tests/test_mutante_import_da_copia.py, tests/test_testes_tocados.py
tests.test_mutante_import_da_copia.ImportDaCopia.test_bin_original_por_link_no_pythonpath_tambem_sai · H=ok · B=falha · prova (asserção)
tests.test_mutante_import_da_copia.ImportDaCopia.test_modulo_de_bin_vem_da_copia_mutada · H=ok · B=falha · prova (asserção)
tests.test_mutante_import_da_copia.ImportDaCopia.test_sem_a_bin_da_copia_no_caminho_o_import_falha_a_vista · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=3
```

## Mutação
- `bin/forge-mutante --cobertura --base cdbcebd4d5a2f3930e351778a8f5d64f21c33972`, rc=0: a única condição mudada (`bin/forge-mutante:309`) tem os dois mutantes declarados.
- A rodada não foi repetida à mão (máquina carregada, o brief a deixa com o CI). No job "mutação (specs do diff)" do PR, os dois mutantes de `tests/mutantes/v049-mutante-import-da-copia.json`, ambos em `bin/forge-mutante:309`, saíram `morreu` (rev `c6a5fabe62a8`, o merge do PR sobre a base `3239cbb1`).

## Controle vermelho: o que a linha diz
Sonda no repositório de brinquedo do próprio teste, sem a `bin/` da cópia no caminho: a linha é `<mutante> · controle vermelho · bin/brinquedo.py`, saída 2. Ela diz o estado e o arquivo mutado; não diz o teste nem a causa (módulo não encontrado). O formato é o mesmo da base, fora deste diff, e a falta já está anotada na triagem do cartão MUTANTE-DEFEITOS-TRIADOS (I2312-0824). Quem receber o vermelho roda o teste declarado para ver a causa.

## Cenários e resultado real
- Módulo de apoio do próprio executor (`forge_semaforo`) importado por nome pelo teste, com a `bin/` da cópia no caminho: vem da cópia (sonda própria, asserção passou).
- Testes em `tests/` com `import forge_*` no texto: nenhum arquivo sem `sys.path.insert` ou `append`, pela busca estática; não prova que todos apontam para a `bin/`.
- Não verificado: a suíte inteira e outras specs com o executor novo (só o CI do PR); Linux apenas. Acessibilidade: n/a.
