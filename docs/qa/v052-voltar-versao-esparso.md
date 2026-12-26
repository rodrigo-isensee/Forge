---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-esparso
commit: de5712205584f68826d7d298424fc34aede99d06
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052, `forge voltar-versao` com checkout esparso (PR 1784, E900.361)

Aprovado. Parecer de quem não escreveu a entrega, sobre o diff `e564fef2..de5712205`. Afrouxamento real: **não**. Em relação à develop, o `git add` passa a levar `--sparse` só com o esparso ligado e só sobre os arquivos restaurados, citados um a um; nenhum teste, invariante ou regra saiu, e a spec de mutantes da v049 só acompanha a linha mudada.

- ci: de5712205584f68826d7d298424fc34aede99d06 verde

Run 51864821708 do head de código concluído com sucesso (só os jobs de push na develop e a cobertura informativa pulados).

## Achados
- A1 (recomendado) bin/forge-voltar-versao:78 · com `sparse.expectFilesOutsideOfPatterns=true` e o esparso ligado, o arquivo alterado fora do cone segue marcado S e fica fora do registro; a volta sai 0 e diz que os arquivos voltaram. Reproduzido em brinquedo (git 2.53). Config rara.
- A2 (recomendado) bin/forge-voltar-versao:76 · com o esparso ligado em git 2.31 a 2.33, `--sparse` não existe e o `git add` da volta falha mesmo com o `.forge/` todo no cone, caso que antes passava. Declarado no PR; não reproduzido (só há git 2.53).

## Perguntas do brief
| Situação | A volta termina? | Registro | Prova |
|---|---|---|---|
| Esparso ligado (com cone e sem cone) | sim, rc=0 | os 3 caminhos esperados, árvore limpa | teste do autor e sonda |
| Desligado depois de ligado | sim, rc=0 | os 3, sem `--sparse` | teste do autor |
| Chave ausente | sim, rc=0 | os 3, sem `--sparse` | teste do autor |
| Chave ligada sem arquivo de padrões | sim, rc=0 | os 3 | sonda |
| Marca posta à mão, sem esparso | sim, rc=0 | os 3, o caminho marcado não entra | teste do autor e sonda |
| Marca posta à mão com mudança local, com esparso | recusa antes de agir (há mudanças não salvas) | nenhum | sonda |
| Ligado com `sparse.expectFilesOutsideOfPatterns=true` | sim, rc=0 | incompleto (A1) | sonda |

Os mutantes declarados cobrem cada condição da linha nova: nunca pôr `--sparse`, pôr sempre, chave presente com valor falso e leitura como booleano; os outros dois guardam o filtro da marca S e o código de saída do `git add`. A ausência da chave cai no mutante de pôr sempre.

## Critério → teste → resultado
| Critério | Teste (`tests/test_voltar_versao_esparso.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.330: a volta registra com o esparso ligado depois da atualização | `test_com_o_esparso_ligado_a_volta_registra_os_arquivos` | pasta do `.forge/` fora do cone | passou; vermelho na base |
| E900.330: o valor é booleano do git | `test_esparso_escrito_de_outro_jeito_tambem_liga` | `yes` | passou; vermelho na base |
| E900.343: sem esparso não passa `--sparse` | `test_sem_o_esparso_registra_os_mesmos_arquivos`, `test_esparso_desligado_depois_de_ligado_nao_leva_sparse` | ausente, falso | passou (guarda: passa na base) |
| Marca posta à mão fica fora | `test_marca_posta_a_mao_fica_fora_do_git_add_e_do_registro` | entrada S | passou (guarda) |
| Falha do `git add` não vira sucesso | `test_git_add_que_falha_sai_1_sem_registro` | código de saída | passou (guarda) |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho e564fef2… --modulos test_voltar_versao_esparso`):

```
vermelho: base=e564fef2ee0e head=de5712205584 módulos=test_voltar_versao_esparso (restrito por --modulos)
revertidos à base: bin/forge-voltar-versao, changelog.d/v052-voltar-versao-esparso.md
com_o_esparso_ligado… · H=ok · B=falha · prova (asserção)
esparso_escrito_de_outro_jeito… · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=4; prova (asserção)=2
```

Testes que alcançam o script, no head: `test_voltar_versao_esparso`, `test_atualizar_grava_git_neutro` e `test_sessao_versao_carregada`, 39 testes OK; `test_atualizar` e `test_conformidade_verde`, 166 testes OK com 3 pulados (dependem de `/proc` que o sandbox não entrega; não contam como aprovados aqui e rodam no CI).

Mutação: o `bin/forge-mutante` local não rodou (rc=2, "a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado"). A prova é do CI no mesmo head, sem a saída por mutante colada:

- `mutação (specs do diff) (tests/mutantes/v052-voltar-versao-esparso.json)`: success, job 160348607730.
- `mutação (specs do diff) (tests/mutantes/v049-atualizar-grava-git-neutro-4.json)`: success, job 160348607662.

`bin/forge-mutante --cobertura --base e564fef2…`: a única condição mudada (`bin/forge-voltar-versao:76`) está coberta pela spec nova.

Acessibilidade e E2E de tela: n/a (comando de terminal, sem mudança de texto).
