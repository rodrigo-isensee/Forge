---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-escopo-spec-n
commit: 04fd55082f1f005684212afb09c3be75549e1e03
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (ENTREGA-ESCOPO-SPEC-N, PR 1032, 1ª rodada, E14.525)

Revisor: tech-lead, não o autor. Diff lido por inteiro: `5beee0a5..04fd5508` (`bin/forge-check`, `tests/test_forge_check_entrega.py`, `tests/mutantes/v048-entrega-escopo-spec-n.json`, `changelog.d/v048-entrega-escopo-spec-n.md`).

- ci: 04fd55082f1f005684212afb09c3be75549e1e03 vermelho (run 46298396890: a parte 4/5 da suíte falhou; reproduzi o teste à mão, ver A1)

## Achados
- A1 (bloqueante) bin/forge-check:10995 · o CI do head está vermelho: test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks dá interpretador 6095596, acima do teto 6094490; com o bin/forge-check da base, o mesmo teste passa (S1, S2)
- A2 (bloqueante) bin/forge-check:11009 · a guarda `cod == 0` (o brief pede que a falha do git não isente) não tem teste do ramo de falha: o mutante que a tira sobrevive aos 9 testes, e o git que falha devolve (128, '') e isentaria (S3, S4)

## Sondas
- S1 · head 04fd5508, python3 -m unittest test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks · espera: OK · obtido: FAILED, 6095596 interpretador, acima do teto de 6094490
- S2 · o mesmo teste com bin/forge-check de 5beee0a5 no lugar · espera: OK · obtido: OK
- S3 · linha 11009 com `if not saida else None` (sem `cod == 0 and`), python3 -m unittest test_forge_check_entrega · espera: FAILED · obtido: OK, 9 testes
- S4 · fc.git('.', 'ls-tree', '0'*40, '--', 'changelog.d/a.md') · espera: código diferente de 0 com saída vazia · obtido: (128, '')

## Parecer
Reprovado. O desenho cabe no pedido (E14.505): um comportamento só, três regras estreitas e `bin/forge-check` com +37 linhas líquidas, dentro do teto H1. Os mutantes M1 a M8 morrem (`bin/forge-mutante`, 1 processo). M2 morre por erro, porque sem a guarda o git é chamado com `raiz=None`, e não por asserção; isso basta. O `--cobertura --base 5beee0a5` dá todas as guardas do diff como cobertas.

- **A1** · `bin/forge-check:10995-11022` · o código novo eleva a contagem de interpretador do corpus dos hooks, que carregam o módulo, e o teto de custo do corpus quebra. Sugestão: tirar o custo do caminho que os hooks percorrem (por exemplo, compilar `SPEC_N` e `CASO_DE_HOOK` só quando forem usados) ou remedir o teto com o motivo no PR, como pede a regra do teto. Quem escolhe é o autor. Severidade: bloqueia, porque sem CI verde não há aprovação.
- **A2** · `bin/forge-check:11009` · `cod == 0` é guarda de requisito explícito no brief ("falha do git não isenta"), e nenhum teste exerce o ramo em que o git falha. Sugestão: um teste em `Realinhados` que chama `escopo_declarado` com um head inexistente (40 zeros) na branch `marca-*`, com `CHANGELOG.md` declarado, e espera `None` para `changelog.d/a.md`. Mais o mutante M9 que tira o `cod == 0 and`; ele vai em `tests/mutantes/v048-entrega-escopo-spec-n-2.json`, porque a spec já tem 8. Severidade: bloqueia (requisito; a guarda pede o teste do ramo de falha, R-REVIEW).
- O A1 da segurança (`le_a_pasta_de_casos` aceita um literal `"hooks"` que não aponta para `tests/hooks/`) fica com o parecer dela, em `docs/security/v048-entrega-escopo-spec-n.md`. Não o refaço aqui. A correção dele e as do A1 e do A2 daqui cabem numa volta única.

Conferido sem achado: a spec -N exige `<slug>.json` declarado por igualdade. O fragmento só conta com o slug `marca-*` e o `CHANGELOG.md` declarado, se estiver ausente no head. O caso de hook só vale com o `tests/test_*.py` declarado. Os dois chamadores com head (`cmd_entrega_conferir` e `escopo_das_voltas`) recebem o head. O chamador em `:3460`, sem head, fica só com a spec -N, o que é coerente. Commit único em Conventional Commits; o fragmento do changelog está presente.
