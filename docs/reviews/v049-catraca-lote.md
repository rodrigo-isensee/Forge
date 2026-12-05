---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-lote
commit: 1f90254f250ccf7bb35c4d11fae870bf44845b78
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.301, PR 1198, lote da catraca da E1.299: I-007 e rótulo cedo I-261)

Instância diferente do autor (entrega E1.299). Review em paralelo com QA e segurança no mesmo head.

## Escopo lido
- Diff `b70f9d18..efd16044` (merge-base com a develop é a `Base-sha`), três commits em Conventional Commits em português, um por mudança: `7b85926b` (I-261, mensagem do rótulo cedo), `af46f216` (I-007, `aprovado_com_a_base`), `efd16044` (fragmento `changelog.d/v049-catraca-lote.md`).
- Código de produção: `tests/catraca.py`, 14 linhas (+12/-2); dentro do teto H1, dois comportamentos pequenos do mesmo arquivo, cortados em dois commits.
- Testes: `tests/test_catraca.py` (+53), mutantes em `tests/mutantes/v049-catraca-lote.json` (M1 a M3).

## Checklist
1. Pedido: faz o que a E1.299 pede para I-007 e para a parte do rótulo cedo do RERUN-RODADA-ANTIGA-TEXTO-VELHO; as duas outras queixas do cartão ficam fora, com sonda (abaixo). Nem mais, nem menos.
2. Regras: `R-CONFORMIDADE` intacta: o rótulo cedo segue sem valer (só o texto da espera muda) e a volta segue barrando a troca de valor da branch; `tests/catraca.py` é protegido e espera o rótulo pela regra dos protegidos, não por afrouxamento. Fragmento em `changelog.d/`, versão e `CHANGELOG.md` intocados; `R-NEUTRO` ok.
3. Legível: `aprovado_com_a_base` é pequena, com docstring que diz a falha fechada; o comentário do I-261 diz por que a espera muda.
4. Erros: `git merge-tree --write-tree` com conflito (código 1) ou git antigo (sem `--write-tree`, erro) devolve a versão aprovada crua, a medida de antes; nunca mais frouxa. Saída vazia com código 0 cairia em `git diff ""`, que falha e vira violação de git (falha fechada de `violacoes_das_regras`).
7. A troca da própria branch não passa. `b` é `base_efetiva` (merge-base com o head), então a árvore mesclada só tem o que a branch de fato trouxe da base. Casos lidos contra o código e cobertos:
   - a base troca outro valor do mesmo teste e a branch só mescla: a árvore mesclada já tem o valor da base, `h` igual a ela, sem perda (`test_valor_que_a_base_trocou_no_mesmo_teste_depois_da_aprovacao_nao_barra`, vermelho antes);
   - a branch troca o seu valor depois do merge: perda contra a árvore mesclada e `(arq, nome)` em `da_branch`, barra (`test_valor_que_a_branch_troca_no_teste_que_a_base_tambem_trocou_barra`);
   - conflito na mesma linha resolvido pela branch com valor próprio: `merge-tree` sai 1, mede contra a aprovada crua, barra (`test_conflito_com_a_base_mede_contra_a_versao_aprovada`);
   - merge "maldoso" (a branch muda o valor dentro do commit de merge) ou a branch desfaz a troca da base: `h` difere da árvore mesclada e do `b`, barra pelo mesmo caminho;
   - sem merge depois da aprovação: `b` é ancestral da aprovada, a árvore mesclada é a da aprovada, igual ao comportamento anterior.
   - Rótulo cedo: o teste confere o texto novo, a ausência de "falta o rótulo do dono" e que o rótulo de outra pessoa segue como falta (`rotulo_do_dono` filtra pelo dono).
   - Guardas do diff e mutantes, um por linha: `if cedo else` (M1), `if cod == 0 else aprovado` (M2), a chamada com a árvore mesclada (M3). A linha `if VALOR_TROCADO in perdas and (arq, nome) in da_branch` só quebrou de linha, sem mudança de semântica.
11/12. Sem teste de ausência sobre alvo mudado; o teste novo usa git real (sem falso de `git`/`gh`); o subprocesso de merge usa `ambiente_de_git()`.
- Cartões que não reproduziram (sondas do autor conferidas): o passo "Rodada mais nova no mesmo head decide" de `.github/workflows/catraca.yml:76-89` existe e o filtro jq, com runs 100 e 200 do mesmo head, dá `1` para `RUN_ID=100` (a rodada antiga reexecutada fica vermelha) e `0` para `RUN_ID=200`; `cancel-in-progress: false` em `.github/workflows/catraca.yml:23`.

## Verificações
- Testes novos (pontuais, ordem do dono de 04/12, trava `pesado` livre): `python3 -m unittest` dos 4 testes novos → `Ran 4 tests in 3.348s OK`.
- Mutantes: não rodados aqui (ordem do dono de 04/12: sem mutação nesta máquina); vale o relato do autor no PR 1198 (`bin/forge-mutante`, 1 processo: M1, M2 e M3 morreram; `--cobertura --base b70f9d18`: guardas cobertas). Leitura: M1 faz aparecer "falta o rótulo do dono", que o teste nega; M3 recobra a troca da base, que o teste exige vazia; M2 mede contra a árvore com marcas de conflito, e o teste exige a violação contra a aprovada.
- ci: efd16044c6351be6260d7cb6911e6d0815375d09 verde
- `gh pr checks 1198` no head efd16044: suíte 10/10, instalação, verificações longas, teto de pulados, passos, catraca e conferência verdes; só `bateria (espera parecer)` pendente, a que depende deste parecer.

## Parecer
Aprovado. O conserto do I-007 tira da conta só a troca que a base fez e a branch trouxe por merge; toda troca da própria branch depois da aprovação, inclusive no teste que a base também trocou e na resolução de conflito, segue barrando, e o conflito ou o git sem `--write-tree` caem na medida antiga, mais estrita. A mensagem do rótulo cedo diz por quê e manda repor, sem mudar quando o rótulo vale.

## Rodada 2 (revalidação, head 1f90254f)
- Delta lido: `forge-check parecer delta docs/reviews/v049-catraca-lote.md` → `revalida: sim (desatualizado: tests/catraca.py mudou depois do parecer ...)`; só o commit `1f90254f` (volta do A1 da segurança): `tests/catraca.py` +6 -2, `tests/test_catraca.py` +22.
- Código: `aprovado_com_a_base` chama `git --attr-source=<ARVORE_VAZIA> merge-tree --write-tree`; a constante é o hash fixo da árvore vazia do git. O `.gitattributes` do head deixa de escolher o driver de merge; o git sem a opção (anterior à 2.40) dá erro e cai no `else aprovado`, a medida mais estrita. O helper `git()` limpa as variáveis `GIT_*`, então nada do ambiente troca a fonte. Sem guarda nova: a linha mudada é a chamada, e as guardas de `tests/mutantes/v049-catraca-lote.json` seguem com o mesmo texto na fonte.
- Teste novo `test_merge_union_no_gitattributes_da_arvore_nao_desliga_o_recuo_ao_aprovado`: conflito da base no mesmo valor, `merge=union` posto na árvore depois da aprovação e a troca do valor pela branch; espera 1 violação contra a aprovada. Usa git real e o merge com `ambiente_de_git()`.
- Verificações (só o teste novo, um processo): no head, `Ran 1 test in 1.084s OK`; com a linha revertida para `git(raiz, "merge-tree", ...)` à mão, `AssertionError: 0 != 1 : []`, `FAILED (failures=1)`: o teste mata a regressão do A1. Restaurado em seguida (`git status` limpo).
- ci: 1f90254f250ccf7bb35c4d11fae870bf44845b78 verde
- `gh pr checks 1198` no head 1f90254f: suíte 10/10, instalação, verificações longas, passos, pareceres, catraca (conferência) e árvore provada verdes; pendente só `catraca (espera rótulo)`, o rótulo do dono, já que o arquivo é protegido.
- Parecer da rodada: aprovado. A volta fecha o A1 sem afrouxar nada: com qualquer atributo da árvore, o conflito recua à versão aprovada.
