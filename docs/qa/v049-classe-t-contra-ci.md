---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-classe-t-contra-ci
commit: 3425d65e5362c5cd182c13f43c3897c9cb75ff09
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: classe T contra o CI (PR 1209, E1.495)

- ci: 3425d65e5362c5cd182c13f43c3897c9cb75ff09 verde
Lido com `gh pr checks 1209` (rascunho): tudo verde no head, fora `bateria (espera parecer)`, pendente por desenho até os pareceres; a `catraca` e a `catraca (conferência)` verdes são as do run 47527529100.

Diff contra a develop: 18 arquivos. Código de produção: `bin/forge-check` (`tres_da_catraca`, lido em `classe` e em `exigidos_do_pr`), mapa `FORGE_CHECK` do `bin/forge-testes`, teto do corpus. Obrigação: `R-QA` e a regra que o PR cumpre (a catraca exige review, QA e segurança em todo PR fora da promoção, E14.727).

## Achados
- A1 (recomendado) tests/test_classe_tres_pareceres.py:63 · a promoção só é testada com `main` e `origin/main`; `refs/heads/` e `refs/remotes/origin/` de BASE_SEM_PREFIXO e `homolog` não têm teste. Um mutante no regex ou na tupla sobrevive.
- A2 (recomendado) tests/hooks/parecer:1 · nenhum caso do corpus, num clone do Forge, falta só o parecer de segurança e bloqueia (os `pr-seguranca-*` são de projeto, por gatilho de diff); a cobertura disso é só no nível do `exigidos_do_pr`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| No Forge, T na develop pede os três e a classe segue T | `TresNoForge.test_t_na_develop_...`; M3 | classe não muda; gatilho da catraca | passou; prova (asserção) |
| N no `exigidos_do_pr` pede os três (herdeiros) | `test_n_no_exigidos_do_pr_pede_os_tres`; M4 | base `refs/remotes/origin/develop` | passou; prova |
| Base por sha não é promoção | `test_base_por_sha_fora_da_promocao_...`; M5 | base sem nome | passou; prova |
| Promoção (`main`, `origin/main`) segue a classe | `test_promocao_segue_a_classe`; M2 | limite da promoção | passou (guarda: passa na base, morre no M2) |
| Raiz que não é o Forge segue a classe | `ProjetoSegueAClasse.test_projeto_t_...`; M1 | fora do Forge | passou (guarda: passa na base, morre no M1) |
| Fixtures dos hooks e do fechamento com os três | `test_fechar_forge_check_real`, `test_hooks_volta_corpus` | review, QA e segurança presentes | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho origin/develop --modulos test_classe_tres_pareceres`:
```
vermelho: base=2191ba4555c2 head=3425d65e5362 módulos=test_classe_tres_pareceres (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, changelog.d/v049-classe-t-contra-ci.md, tests/apoio_volta_unica.py
...ProjetoSegueAClasse.test_projeto_t_pede_so_o_review · H=ok · B=ok · não prova (passa na base)
...TresNoForge.test_base_por_sha_fora_da_promocao_pede_os_tres · H=ok · B=falha · prova (asserção)
...TresNoForge.test_n_no_exigidos_do_pr_pede_os_tres · H=ok · B=falha · prova (asserção)
...TresNoForge.test_promocao_segue_a_classe · H=ok · B=ok · não prova (passa na base)
...TresNoForge.test_t_na_develop_pede_os_tres_sem_mudar_a_classe · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=2; prova (asserção)=3
```
Os dois que passam na base são guardas negativas (o comportamento antigo já era o esperado); a prova deles é a mutação M1 e M2, na spec do autor.

## Testes afetados
`LC_ALL=C.UTF-8 FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_classe_tres_pareceres tests.test_hooks_volta_corpus tests.test_fechar_forge_check_real`: OK, no head.

## Mutação
Spec `tests/mutantes/v049-classe-t-contra-ci.json`, M1 a M5: um por linha de guarda mudada no diff (`e_o_forge`, `BASES_DE_PROMOCAO`, os dois `or gatilho_dos_tres`, a união `{*tipos, *tres}`); conferida contra o diff, sem linha de guarda sem mutante. Não rodei os mutantes aqui (a ordem do brief proíbe nesta máquina) e não há check de mutação no CI deste PR: a rodada fica por conta do autor; este parecer não afirma "morreu".

## Corpus dos hooks e fixture modelo
A fixture modelo do corpus ficou sem o parecer de segurança (com ele o corpus iria a 7872 subprocessos). Isso não deixa caso do hook sem cobertura de bloqueio de classe: as 10 fixtures de `tests/hooks/parecer/` e o `test_fechar_forge_check_real` trazem os três, e a exigência dos três está provada no `forge-check`; a lacuna é a do A2 (caso de clone do Forge com só a segurança faltando), recomendado. O teto novo (6816 subprocessos, 7150166 passos) tem a decisão do dono de 2026-12-05 10:34 (1a); passos abaixo dos +6,7% autorizados.

## CI e o vermelho antigo
As rodadas da `catraca (conferência)` e da `catraca` do run 47527444861 caíram pelo passo "Rodada mais nova no mesmo head decide": "há N rodada(s) mais nova(s) da catraca neste head; esta não decide" (falha por desenho, não defeito). A do run 47527529100, mais nova no mesmo sha, está verde, e é a que `gh pr checks` lista. O vermelho antigo não decide nem segura o merge pelo desenho da catraca, que cede à rodada mais nova. O check `bateria` ainda não passou: espera este parecer e os dos outros portões.
