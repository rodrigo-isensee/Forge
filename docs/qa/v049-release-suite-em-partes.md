---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-release-suite-em-partes
commit: e64c7ae7511a9054b26b36d9f4be5004f1c1942e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049 (suíte da release em 10 partes, PR 1684)

Etapa E1.3488, brief v049-qa-engineer-787, base `bdc2e194a4fb048b2b4e87188f0e1ce67d9c0cf6`.

- ci: e64c7ae7511a9054b26b36d9f4be5004f1c1942e verde

## Parecer
Aprovado, sem achado. **Afrouxamento real: não.** A publicação continua exigindo a prova da árvore ou a suíte inteira verde com o teto de pulados. O passo "Tag e release" não muda. Os três testes com valor trocado mantêm a garantia. O rótulo `afrouxa-regra` vem de o caminho ser protegido.

O workflow só roda no push na `main`: o grafo real, o `if` da publicação, os artefatos e os tempos nesse evento não foram executados por ninguém. O roteiro abaixo cobre isso.

## Critério → teste → resultado
Critérios tirados do texto da etapa E1.3462. As classes citadas são `SuiteEmPartesNaRelease` (S), em `tests/test_ci_workflow.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 a suíte cabe no limite | S `test_partes_e_teto_iguais_aos_da_develop`; CI do PR | 10 partes, teto de 15 min por parte | passou: a parte mais lenta levou 8 min 40 s (run 51400329538); no push na `main`, não medido |
| CA-2 sem pular teste | S `test_partes_e_teto_iguais_aos_da_develop`; job do teto no CI | soma dos pulados das 10 partes | passou: `OK (skipped=1)` |
| CA-3 só publica com prova ou tudo verde | S, os testes de parte que falha, cancelada, pulada, árvore em falha, teto vermelho e prova com parte rodada | falha, cancelado, pulado, vazio, `provada` diferente de `true` | passou |
| CA-4 um comportamento, até 150 linhas | diff de `release.yml` | 150 linhas | passou: +117 −7 |
| CA-5 ataques antes do código | histórico da branch | n/a | não verificável: o primeiro commit (`33b1d57ea`) traz o código e os testes juntos |

## Cenários e resultado real

### Vermelho antes do verde
`forge-testes --vermelho bdc2e194a4fb048b2b4e87188f0e1ce67d9c0cf6 --modulos test_ci_workflow,test_ci_local,test_suite_partes,test_forge`, recorte das linhas que não são "não prova (passa na base)". Encurtei os nomes (sem `tests.`, classe como S) e tirei a linha dos arquivos mantidos no HEAD:

```
vermelho: base=bdc2e194a4fb head=230d0a6497ee módulos=test_ci_workflow,test_ci_local,test_suite_partes,test_forge (restrito por --modulos)
revertidos à base: .github/workflows/release.yml, changelog.d/v049-release-suite-em-partes.md, docs/reviews/v049-release-suite-em-partes.md, docs/security/v049-release-suite-em-partes.md
test_ci_local.LeituraDosWorkflowsTest.test_rapida_e_bateria_rodam_a_suite_pelo_script_dividido · H=ok · B=falha · prova (asserção)
S.test_as_partes_e_o_teto_so_pulam_com_a_arvore_provada · H=ok · B=falha · prova (asserção)
S.test_controle_publica_com_a_prova_ou_com_partes_e_teto_verdes · H=ok · B=erro · prova (exceção)
S.test_job_da_arvore_em_falha_nao_publica · H=ok · B=erro · prova (exceção)
S.test_o_agregador_le_os_resultados_certos_e_o_release_so_depende_dele · H=ok · B=falha · prova (asserção)
S.test_partes_e_teto_iguais_aos_da_develop · H=ok · B=falha · prova (asserção)
S.test_partes_puladas_sem_prova_nao_publicam · H=ok · B=erro · prova (exceção)
S.test_prova_com_parte_que_rodou_nao_publica · H=ok · B=erro · prova (exceção)
S.test_teto_de_pulados_vermelho_nao_publica · H=ok · B=erro · prova (exceção)
S.test_uma_parte_cancelada_nao_publica · H=ok · B=erro · prova (exceção)
S.test_uma_parte_que_falha_nao_publica · H=ok · B=erro · prova (exceção)
test_forge · sem veredito (prazo, sinal ou executor sem registro em H,B)
test_suite_partes.FiacaoDoCI.test_partes_pulam_a_suite_so_com_a_arvore_provada · H=ok · B=erro · prova (exceção)
sem veredito: volta ao autor; não vale como vermelho nem como já falhava.
rc=2
```

O `rc=2` vem só do módulo `test_forge`, que passou dos 600 s nas duas cópias nesta estação. A classe que o diff altera foi rodada à parte, numa cópia com o `release.yml` da base, junto das outras duas classes alteradas (`python3 -m unittest tests.test_forge.CI tests.test_suite_partes.FiacaoDoCI tests.test_ci_local.LeituraDosWorkflowsTest`):

```
FAIL: test_release_com_permissao_por_job (tests.test_forge.CI)
AssertionError: Lists differ: ['release', 'testes'] != ['arvore', 'partes', 'pulados', 'release', 'testes']
ERROR: test_partes_pulam_a_suite_so_com_a_arvore_provada (tests.test_suite_partes.FiacaoDoCI)
FAIL: test_rapida_e_bateria_rodam_a_suite_pelo_script_dividido (tests.test_ci_local.LeituraDosWorkflowsTest)
Ran 42 tests
FAILED (failures=2, errors=1)
```

### Mutação (só a do CI)
- No head revisado (run 51400329538), as duas specs de `tests/mutantes/` terminaram com todos os mutantes mortos: 9 na primeira e 6 na segunda, `base=bdc2e194a4fb048b2b4e87188f0e1ce67d9c0cf6`.
- No envio anterior (run 51399456011) sobreviveu um, o de `release.yml:153` que troca "parte em success" por "parte diferente de failure". O teste só cobria a parte cancelada com o teto pulado. O commit `e64c7ae75` acrescentou a parte cancelada, pulada ou vazia com o teto verde, e o mesmo mutante morre no head revisado.
- `bin/forge-mutante --cobertura --base bdc2e194a4fb048b2b4e87188f0e1ce67d9c0cf6`: toda linha de guarda aparece como `coberta`; as duas `texto sem mutante` são o cabeçalho do job `arvore` e o `timeout-minutes` dele.

### Tabela do agregador
O `run` do job `testes` deste head, executado em bash em 750 combinações (árvore, partes e teto com 5 resultados; `provada` com 6 valores): 6 publicam. Uma é `provada` = `true` com partes e teto pulados. As outras 5 são os demais valores de `provada`, com árvore, partes e teto em success.

### Limite dos testes
A comparação com a develop cobre o `run` dos três passos, não o `env:` do passo, a versão do Python nem o `fetch-depth`. Pela leitura, um desvio nesses pontos deixaria o job vermelho, sem publicar.

## Roteiro da próxima promoção à main

### Antes de mesclar o PR `homolog` → `main`
1. A `homolog` traz este conserto: `git show origin/homolog:.github/workflows/release.yml` mostra `suite-partes.py`. O push usa o workflow do commit que entrou.
2. Anote a versão do `plugin.json` e compare com `gh release list`. Em 2026-12-23, a `main` (`7fd066e4`) está na 0.50.5 e a última release é a v0.50.4, por causa do run 51364193020 cancelado. Se a promoção levar versão maior, a 0.50.5 não ganha tag nem release, e as notas da release nova não trazem as dela. Quem promove decide antes se isso é aceitável.

### Depois do merge, nesta ordem
1. `gh run list --workflow Release --limit 1`: há um run com o SHA do merge. Sem run, a publicação não começou.
2. Job `arvore` (até 5 min): em success. O resumo diz `árvore provada na develop: true` ou `false`.
3. Com `true`: `partes` e `pulados` ficam `skipped` (a matriz pulada aparece como um job só, com `${{ matrix.parte }}` no nome). Esse caminho não exercita o conserto do tempo.
4. Com `false`: 10 jobs `parte K/10` em success, cada um abaixo de 15 min (acima de 12 min é aviso), e depois o teto com `OK`.
5. Job `testes`: o log traz `árvore: success (provada: …); partes: …; pulados: …`.
6. Job `release`: **em success, nunca `skipped`**.
7. Prova da publicação: `gh release view vX.Y.Z` responde e `git ls-remote origin refs/tags/vX.Y.Z` é o SHA do merge.

### Sinais de que a publicação falhou
- **Run verde com o job `release` em `skipped`.** É o sinal mais fácil de perder: seria o `if` do `release` errado no caminho com a prova, que só este primeiro run exercita.
- Run vermelho ou cancelado, por árvore, parte, teto ou agregador. Falha fechada: nada foi publicado.
- Job `release` verde com `vX.Y.Z já existe; nada a publicar` no log, quando se esperava versão nova.
- `gh release view vX.Y.Z` sem resposta, qualquer que seja a cor do run.
- Job `release` vermelho **depois** do `gh release create`: a release saiu e o que falhou foi a marca `sem-guarda`. Repetir o job sai verde no "já existe" sem criar a marca; confira a marca à parte.

### Repetição
Leia o log antes (só repita com motivo escrito de infraestrutura). Os artefatos das partes duram 1 dia: dentro dele, repetir só os jobs que falharam deve bastar (não ensaiado); depois, o teto fica vermelho e é preciso repetir o run inteiro. Falha real de teste se corrige pela `develop`. Repetir o run 51364193020 não usa este conserto.
