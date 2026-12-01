---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-pareceres-certos
commit: ea4d494bfbe024eeb3363c2ee4859be2b726acc8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048

Review do PR 1099 (E14.1052; revalidação da volta 1, E14.1063), só o diff contra a `develop` (Base-sha e71f97ba..ea4d494b): `bin/forge-check` (`linhas_de_entrega`, `parecer_ancorado`, `parecer_sem_peso`, `reprovado_na_branch`), testes em `tests/test_conferencia_dois_pedidos.py`, mutantes em `tests/mutantes/v048-entrega-pareceres-certos{,-2,-3}.json`, mutantes antigos realinhados e o fragmento `changelog.d/v048-entrega-pareceres-certos.md`.

## Achados
- A2 (recomendado) bin/forge-check:3492 · `reprovado_na_branch` recusa também a volta legítima de um portão não exigido (reprovado em X, novo brief selado, aprovado em Y): sem registro de autoria vira "fora do declarado"; `test_reprovado_sob_aprovado_de_outro_brief_segue_fora` modela esse fluxo. Falha fechada; vira cartão.

## Revalidação (volta 1)
Delta lido: `forge-check parecer delta docs/reviews/v048-entrega-pareceres-certos.md`, intervalo c1aa1f0b..ea4d494b; no domínio `bin/forge-check`, `tests/test_conferencia_dois_pedidos.py`, `tests/mutantes/v048-entrega-pareceres-certos{,-2,-3}.json` e `tests/mutantes/revisor-wt-e6a-3.json`.

- **A1 resolvido.** `parecer_sem_peso` (bin/forge-check:3488) exige o `commit:` na união dos `revisados_selados` do portão do `tipo` dos pedidos do par; `commit:` ausente ou fora cai fechado. Soma o `veredito_trocado` desde o Base-sha (3490) e, para o aprovado, o `reprovado_na_branch` (3492, `--full-history`; o git que falha conta como reprovado). Testes: `test_parecer_sem_ancora_trazido_por_merge_segue_fora`, `test_reprovado_trocado_por_aprovado_segue_fora`, `test_reprovado_em_outro_arquivo_da_pasta_segue_fora`, `test_portao_nao_chamado_segue_fora`, `test_git_que_falha_conta_como_reprovado`.
- **Isenção do M2 só com autoria** (3787): `isento = (ancorado or sem_peso) and autoria_do_parecer(...)`; `test_parecer_ancorado_sem_autoria_do_papel_segue_superado` prova o ramo de falha (sonda S3 da segurança).
- **"Portão não exigido" estreito demais?** Em um caso, sim (A2). A âncora no `commit:` não estreita o fluxo normal, porque o revisor grava o `Revisar-sha:` do brief dele. O `reprovado_na_branch`, porém, recusa a volta legítima do mesmo portão (reprovado num brief, aprovado no brief novo) quando falta o registro de autoria do papel: o arquivo não cai no `elif autoria_do_parecer` e termina em "fora do declarado". Pelo frontmatter, esse caso e o forjado são iguais, os dois com brief selado; só a autoria os separa. O erro é para o lado fechado (barra a entrega, não deixa passar parecer) e o portão não pesa na classe, por isso fica recomendado. Sugestão para o cartão: aceitar o aprovado cujo `commit:` é o `Revisar-sha:` do brief selado mais recente do portão, com o reprovado num anterior, ou documentar que a volta de portão não exigido pede a autoria.
- **Mutantes.** EPC-M14 a M21 novos; EPC-M5 e e6a-3 M14/M15 realinhados para a linha `isento`, com o mesmo sentido; nenhum afrouxa.

## Parecer
Aprovado. As conclusões da 1.ª rodada seguem: nada aceita parecer de outra branch (`branch:` igual e selo por `revisados_selados` com a branch) e nada afrouxa sem âncora (o `sem_peso` agora exige o `commit:` no Revisar-sha selado, e a isenção do M2 exige a autoria).

Rodei (no head ea4d494b, cópia própria):
- `python3 -m unittest tests.test_conferencia_dois_pedidos`: "Ran 39 tests in 59.496s · OK".
- `bin/forge-mutante --processos 1 --base c1aa1f0b... tests/mutantes/v048-entrega-pareceres-certos.json ...-2.json ...-3.json`: 21 "morreu" (EPC-M1 a EPC-M21), rc 0; `tests/mutantes/revisor-wt-e6a-3.json`: M14 e M15 "morreu".
- `bin/forge-mutante --cobertura --base c1aa1f0b...`: toda linha de guarda mudada "coberta" (3490, 3492, 3784, 3787, 3788).

CI (`gh pr checks 1099`, head ea4d494b, run 46659141936): verdes as 10 partes da suíte (3.12), `teto de pulados (python 3.12)`, `bateria (python 3.14)`, `bateria (passos)`, `bateria (verificações longas)`, `bateria (pareceres)`, `instalação (python 3.14)`, `árvore já provada na develop` e `catraca (conferência)`; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, fora do G3.

- ci: ea4d494bfbe024eeb3363c2ee4859be2b726acc8 verde
