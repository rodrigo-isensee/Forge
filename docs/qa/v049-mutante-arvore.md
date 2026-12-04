---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-arvore
commit: 38656bb603d5d8a88918ac0edba5cbfd65ba878f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049-mutante-arvore (PR 1177, E1.202), revalidação no head 38656bb6

- ci: 38656bb603d5d8a88918ac0edba5cbfd65ba878f verde

Escopo: só o delta `ee59089e..38656bb6` (`bin/forge-abrir-pr`, dois testes, mutante AT11). O parecer anterior (head ee59089e, reprovado) tinha o A1.

## A1 fechado
`bin/forge-abrir-pr:58` agora chama `forge-mutante --conferir --base <mb> --rev HEAD`. O portão lê a spec do commit do PR; spec quebrada no commit e corrigida ou apagada só na árvore sai rc 1 sem chamar o `gh` (S2 e S3).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| portão julga o commit do PR, não a árvore (A1; S2, S3) | `AbrirPr.test_spec_quebrada_no_commit_e_mexida_so_na_arvore_sai_1_sem_gh` | spec corrigida ou apagada só na árvore | passou; vermelho na base ee59089e |
| `--conferir --rev HEAD` lê a spec quebrada do commit (S1 a S3) | `Conferir.test_rev_head_le_a_spec_quebrada_do_commit_mesmo_corrigida_ou_apagada_na_arvore` | árvore limpa, corrigida, apagada | passou; guarda de regressão (já passa na base, o `--rev` existia) |

## Vermelho antes do verde
`bin/forge-testes --vermelho ee59089e --modulos test_forge_abrir_pr`:
```
vermelho: base=ee59089ec647 head=38656bb603d5 módulos=test_forge_abrir_pr (restrito por --modulos)
revertidos à base: bin/forge-abrir-pr, changelog.d/v049-mutante-arvore.md, docs/qa/..., docs/reviews/..., docs/security/...
tests.test_forge_abrir_pr.AbrirPr.test_spec_quebrada_no_commit_e_mexida_so_na_arvore_sai_1_sem_gh · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=34; prova (asserção)=1
```
`--modulos test_forge_mutante`: `contagem: não prova (passa na base)=170; prova (asserção)=1`. O teste novo de lá é guarda de regressão da sonda S1 (o `--rev` já existia na base ee59089e), esperado. Nenhum teste cai no HEAD.

## Mutantes
`bin/forge-mutante --base ee59089e tests/mutantes/v049-mutante-arvore-2.json` (carga abaixo de 8), rc 0:
```
base=ee59089ec647 mb=ee59089ec647 rev=38656bb603d5
AT9 · morreu · bin/forge-mutante:900
AT10 · morreu · bin/forge-mutante:1300
AT11 · morreu · bin/forge-abrir-pr:58
```
A única linha de guarda mudada no delta (`bin/forge-abrir-pr:58`) tem mutante (AT11); zero sobreviventes.

## CI
Run CI do head 38656bb6 (47297787620) concluído com sucesso: suíte partes 1 a 10, bateria 3.14, instalação, bateria (pareceres), teto de pulados verdes; os `skipped` são de push na develop. A suíte completa não foi rodada aqui.
