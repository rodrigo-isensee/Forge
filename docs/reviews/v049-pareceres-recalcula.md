---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-recalcula
commit: d43cc36bee3680e7f5a586bdd5fa995d443c9b64
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2301, PR 1501: revalidação só do delta da volta E1.2290)

## Escopo lido
Revalidação (`R-REVIEW`). Li só a saída de `forge-check parecer delta docs/reviews/v049-pareceres-recalcula.md`, com o intervalo `28d1f8e3..d43cc36b` (`revalida: sim`). No domínio estão `.github/workflows/pareceres.yml`, `changelog.d/v049-pareceres-recalcula.md`, `tests/mutantes/v049-pareceres-recalcula.json`, `tests/mutantes/v049-pareceres-recalcula-2.json`, `tests/test_pareceres_recalcula.py` e `tests/test_pareceres_recalcula_jq.py`. O último é o teste do QA, lido só como cobertura. O parecer anterior (E1.2272, no `28d1f8e3`) foi reprovado com A1 e A2 bloqueantes e A3 recomendado. Fora do delta, não reli nada. A volta tem um commit de código, `d43cc36b`, com uns 10 linhas de código no workflow, dentro do H1.

## Verificação
- `gh pr checks 1501` no head `d43cc36b`: o run 49465531630 concluiu verde, com a suíte 10/10, a instalação, as verificações longas, a mutação das duas specs do diff, a lista das specs, o teto de pulados e `bateria (pareceres)`. Só ficam de fora `bateria`, `catraca` e os jobs de push na develop, que foram pulados.
- Testes do item: `python3 -m unittest tests.test_pareceres_recalcula tests.test_pareceres_recalcula_jq` rodou 17 testes, OK.
- `shellcheck -s bash` no `run:` extraído do workflow: rc 0, sem aviso.
- `bin/forge-mutante --conferir --base 8790562b`: rc 0, com "o trecho de cada spec do diff está no lugar".
- `bin/forge-mutante --cobertura --base 28d1f8e3`: rc 0. As guardas novas ou mudadas de `pareceres.yml:58`, `:59`, `:60` e `:63` estão cobertas pelas duas specs.
- Sonda na API real, com o filtro do PR extraído do workflow: `gh api repos/<repo>/commits/28d1f8e3…/pulls` devolveu `d43cc36b`, o head do PR 1501. A busca do run por esse head achou o run 49465531630, que é o run atual. O caso do A1, com o status no `Revisar-sha` ancestral, agora acha o run do head.

## Leitura
1. **A1, resolvido.** O PR sai de `commits/<sha>/pulls`. O filtro exige um PR aberto, com `head.repo` e `base.repo` iguais ao repositório, e o run é buscado pelo `head.sha` desse PR, nunca pelo sha do status (`pareceres.yml:57-61`). Sem PR, a saída é limpa, sem chamar a busca do run. Com o `head.repo` nulo (fork apagado), o filtro não devolve nada; o jq real confirma.
2. **A2, resolvido.** Os mutantes ganharam ids com prefixo próprio, e a spec nova cobre as 4 guardas da volta. O `--conferir` sai com rc 0.
3. **A3, resolvido.** O `gh` falso agora casa o valor exato: `commits/$SHA/pulls ` e `head_sha=$HEAD -f`, com espaço. Uma busca pelo sha ancestral não acha run, o que segue a mesma regra da plataforma (checklist, item 12). Há teste do par ancestral/head, que afirma que nenhuma chamada leva `head_sha=<sha do status>`. Há também os testes do ramo sem PR (uma chamada só) e da falha da API de pulls. O filtro do PR roda com jq real sobre os casos fechado, fork, fork apagado, outra base, nome parecido e lista vazia.
4. **Recomendados da volta:**
   - O aviso `::warning::` no run em andamento tem teste.
   - O comentário da concurrency agora está correto: 1 em curso, 1 pendente, e o mais novo substitui o pendente.
   - O comentário do `if:` explica que a defesa de fork está nos filtros.
   - O changelog foi atualizado.
   - O commit está em Conventional Commits em português.
5. **Nada novo bloqueia no delta.** Fica um recomendado, abaixo.

## Achados
- A1 (recomendado) tests/test_pareceres_recalcula.py:134 · o jq do filtro do PR roda com PATH fixo /usr/bin:/bin, mas o setUp procura o jq no PATH do ambiente; com jq em /usr/local/bin o teste dá erro confuso em vez da mensagem. Use o PATH do ambiente, como faz o test_pareceres_recalcula_jq.

## Parecer
Aprovado. Os dois bloqueantes do parecer anterior estão corrigidos e provados: o A1 por teste com o falso estrito e por sonda na API real, e o A2 pelo `--conferir` com rc 0. O recomendado anterior (A3) também foi atendido. O A1 recomendado desta rodada vira cartão depois do merge. Arquivo protegido em `.github/workflows/`: o rótulo `afrouxa-regra` é do dono, depois das revisões.

- ci: d43cc36bee3680e7f5a586bdd5fa995d443c9b64 verde
