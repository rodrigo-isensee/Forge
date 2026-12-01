---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ci-reusa-bateria
commit: 6d69ac62a7296a915057e3f46dc8cad4816caf35
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 · selo da árvore testada, reaproveitamento da bateria no push da develop (E14.839, E14.858; review E14.867)

Primeira rodada do PR #1072 (rascunho), no head 6d69ac62, diff contra a develop (base 7cc653a3): `.github/workflows/ci.yml`, `scripts/arvore-testada.py`, os testes, as specs de mutante e o fragmento do changelog.

- ci: 6d69ac62a7296a915057e3f46dc8cad4816caf35 verde

O `gh pr checks 1072` dá todos os checks concluídos em pass no head, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo. A suíte 3.12 rodou nas 5 partes. Os jobs de push na develop foram pulados, como devem num PR.

## O que o pedido pede e o que foi conferido
A ordem do dono (pedido v048, E14.839) pede que a develop reaproveite a bateria do PR quando a árvore é a mesma, sem custo e sem afrouxar o check exigido.

- **Nenhum check exigido some.** O diff de `ci.yml` só acrescenta dois passos ao job `arvore` (`id: testada` e o passo final `árvore testada <árvore>`). Nenhum job foi removido ou renomeado, e nenhum `needs`, agregador ou `if:` de job mudou. O teto de 14 jobs volta a passar (era a falha 4/5 da volta). A lista do `gh pr checks` traz os mesmos nomes de check.
- **Árvore diferente sem selo válido roda tudo.** Com a árvore do head diferente da do commit, `bateria_do_run_do_pr` recebe `selo=arvore` e só prova com quatro condições: um único job `árvore já provada na develop` em success, no mesmo run, head e tentativa da `bateria`; um único passo `árvore testada <selo>` com a árvore exata em success; e a `bateria` verde. Faltou qualquer uma, devolve False, e o `arvore-envio`, que não mudou, roda as 5 partes. `test_e14_839_sem_selo_ou_selo_que_nao_vale_roda_a_suite_inteira` cobre 15 casos de abuso.
- **O caminho antigo não afrouxa.** Com a árvore do head igual à do commit, `selo=None`, e as duas comparações (`anterior...cabeca` e `base...cabeca`) continuam exigidas (`test_e14_839_o_selo_nao_afrouxa_o_caminho_da_arvore_igual`, M4, M10).
- **Raciocínio do selo.** O run `pull_request` faz checkout do merge de teste (`refs/pull/N/merge`) e roda o `ci.yml` dessa mesma árvore. Se essa árvore é a do commit da develop, o conteúdo já foi testado pela `bateria` do mesmo run, com o workflow que agora está na develop. Conferi no run real 46545841657: o passo saiu `árvore testada 5fc2c70d…` em success, e o `merge_commit_sha` 6ba4e67a do PR tem a árvore 5fc2c70d (pais 7cc653a3 e 6d69ac62).
- **Segurança do passo.** O valor vai por `env:` (sem `${{ }}` dentro do `run:`). Não há ação de terceiro nem segredo, e o passo só roda em PR para a develop. O mérito é do `security-engineer` (`R-SEGURANCA`), que dá parecer no mesmo head.
- **Tamanho (H1).** Cerca de 35 linhas de código entre `ci.yml` e `scripts/arvore-testada.py`, fora testes e specs: um comportamento só.

## O que foi rodado
- `python3 -m unittest tests.test_arvore_testada tests.test_suite_partes.FiacaoDoCI`, com ambiente limpo: 55 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-mutante-selo-arvore.json --processos 1` (rev 6d69ac62a729): os 16 morreram (M1 a M14, M16, M17).
- `bin/forge-mutante --cobertura --base 7cc653a3…`: todas as guardas mudadas de `scripts/arvore-testada.py` estão cobertas (:171, :175, :220, :225 a :229, :234). `.github/workflows/ci.yml` sai `não coberto`: são `if:` de workflow sem execução local, lidos pelo teste de fiação, e a falha é fechada (selo ausente só desliga o reaproveitamento).
- AE-M6 de `v0481-f6-arvore-envio.json` foi atualizado para a fonte nova e passou no CI (parte 5/5).

## Achados
- A1 (recomendado) scripts/arvore-testada.py:170 · `selada` é True quando a árvore do head difere, ou seja, quando o selo ainda falta. O nome diz o contrário. Sugestão: `pede_selo` ou `arvore_do_head_difere`.
- A2 (recomendado) scripts/arvore-testada.py:177 · No caminho do selo, o motivo de sucesso diz "árvore X igual à do head", o que é falso no log do push. A falha da :178 não cita o selo. Sugestão: texto próprio quando `selada`.
- A3 (recomendado) .github/workflows/ci.yml:253 · Num run só de parecer (CI-SEM-REPETIR), o selo marca uma árvore em que as partes não rodaram, e a equivalência depende do `base.sha` do evento. Sugestão: selar só se `HEAD^1` for igual a `BASE_SHA`, ou não selar quando `so_parecer`.
- A4 (recomendado) tests/mutantes/v048-mutante-selo-arvore.json:1 · São 16 mutantes num arquivo só. A regra de guardas do diff pede abrir `<pedido>-2.json` depois de 8. A numeração pula o M15.

## Parecer
Aprovado. O item cumpre a ordem do dono: reaproveita a bateria pela árvore do merge de teste, falha fechado e não mexe em check exigido. O CI está verde no head, e os 16 mutantes declarados morrem. Os quatro achados são recomendados e viram cartão depois do merge (`R-REVIEW`). O A3 não é bloqueante porque a mesma equivalência de "só parecer" já é aceita pelo check exigido do PR (a `bateria` do run reaproveitado), e o selo não a amplia. Commits: 4d1b8f8d e 6d69ac62 repetem a mesma mensagem. Fica como observação para o squash do merge.
