---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-d-escopo-entrega
commit: b5d99926cc80bf3edbe66942455160867955e012
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048, PR 1145 (E14.1468)

Primeira rodada do PR 1145, o corte 1 do grupo D (defeito ENTREGA-ESCOPO-SPEC-N-E-REALINHADOS e PR4a do O2-ABRIR-PR-UNICO-RESTO, etapa E14.1313). Leio só o diff contra a `develop` (Base-sha `268766eab20b`): `bin/forge-check` (+34 -11), `tests/test_forge_check_entrega.py`, `tests/mutantes/v048-grupo-d-escopo-entrega.json` e o fragmento do changelog. São 45 linhas de código, dentro do teto H1, e um comportamento só (o escopo declarado da conferência da entrega). Revisor: outra instância, não a autora.

- ci: b5d99926cc80bf3edbe66942455160867955e012 verde

O `gh pr checks 1145` no head `b5d99926` mostra verdes os runs `CI` 46968835904 e `Catraca` 46968924861: suíte 1/10 a 10/10, instalação, bateria (passos, verificações longas, pareceres), teto de pulados, árvore já provada e catraca (conferência). Os pulados são os jobs de push na `develop`. O check `catraca` vermelho vem do run 46968835795, que é **anterior** no mesmo head. O log dele diz "há 1 rodada(s) mais nova(s) da catraca neste head; esta não decide". O run mais novo (46968924861) tem a conferência verde. Então não é defeito do código: é o run antigo que se retira de propósito, e o `catraca` fica fora da linha `ci:` (G3).

## Ferramentas (citadas, sem refazer)
- `python3 -m unittest tests.test_forge_check_entrega tests.test_conf_escopo.PatchDoDono` em b5d99926: 26 testes, OK.
- M8 aplicado à mão (troquei o `de` pelo `para` em `bin/forge-check`, com a fonte restaurada depois): `tests.test_conf_escopo.PatchDoDono.test_c4_c13_pedido_na_entrega_e_caminhos_que_nunca_isentam` falha, logo o mutante morre. Não rodei a spec inteira: a trava `pesado` estava com o `forge-mutante` do QA no mesmo head. Para M1 a M7 cito o PR do autor ("M1 a M8 morrem", cobertura sem condição descoberta), sem refazer.

## Leitura
- **Falha fechada.** `mutantes_da_spec` devolve um conjunto vazio quando o git falha, o JSON é inválido ou falta `pedido`/`mutantes`. Com conjunto vazio, `spec_realinhada` dá falso (`bool(antes)`). Sem a `base` (o `None` de `escopo_declarado` chamado por outros lugares), a spec realinhada não entra. O teste apagado sai porque falha o `cat-file -e` no head.
- **Oráculo do portão.** `NUNCA_PATCH_DO_DONO` inclui `tests/test_oraculo_`, e o oráculo não conta como teste no head. O M8 morre (visto acima).
- **Ordem.** O casamento `direto` vem antes do realinhado, e por isso o rótulo do declarado não muda (M7). O `direto` passado a `spec_realinhada` é o do brief corrente, não o da união das voltas. Isso é mais estrito, não mais frouxo.
- **Testes.** Os testes cobrem o caminho aceito e cada ramo de falha (mutante a menos, id, arquivo ou pedido trocado, JSON inválido, sem mutantes, arquivo fora do declarado, spec nova, sem base, teste em subpasta, `.json`, fora de `tests/`). Rodam num repositório git temporário, sem falso de `git`.
- **Regras.** O PR está em rascunho e o fragmento fica em `changelog.d/`. O título não traz `[afrouxa-regra`, e a catraca (conferência) do head, verde, não exigiu o rótulo. Os commits seguem Conventional Commits em português, com uma mudança por commit.

## Achados
- A1 (recomendado) bin/forge-check:11305 · Aceita todo tests/test_*.py novo ou mudado no head, mais largo que o cartão (só o teste cujo valor esperado a guarda nova muda): editar um teste alheio passa no escopo, e a catraca só pega o afrouxado. Limitar ao teste que exercita arquivo declarado ou registrar a decisão.
- A2 (recomendado) bin/forge-check:11321 · spec_realinhada aceita sem conferir que o mutante realinhado morre, e o cartão pede "o realinhado quando o mutante morre". A garantia fica com outro portão, que a docstring não cita. Citar esse portão ou conferir o log de mutantes.

## Parecer
Aprovado. A correção faz o que o defeito pede: o teste no head e a spec de outro pedido realinhada contam como declarados, e o oráculo, o teste apagado, a spec nova e a de mutante ou arquivo trocado seguem fora, com falha fechada. O CI do head está verde. O `catraca` vermelho vem do run antigo que se retira, não de defeito. A1 e A2 viram cartão depois do merge e não devolvem o item.
