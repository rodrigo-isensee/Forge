---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-bp12-dado-real-cedo
commit: db66fffe0a4eb37c7a4c562efab60893e30ff19f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (#1058, BP12-DADO-REAL-CEDO, E14.755, 1ª rodada, E14.762)

1ª rodada completa no head db66fffe, diff `c7616aea..db66fffe`: 1 commit, 2 arquivos (`skills/qa-testing/SKILL.md` +1, fragmento `changelog.d/v048-bp12-dado-real-cedo.md` +2). Só texto, sem código.

## Conferido
- Escopo (E14.755): a faixa pede (a) prova de dado real ou amostra anonimizada no discovery antes de painel simulado e (b) o QA não aprova teste de banco ou navegador que não rodou. A parte (a) já está na develop (`skills/ux-design/SKILL.md:13`, pelo #832), como o fragmento registra; o PR entrega só a (b), em `skills/qa-testing/SKILL.md:44`. Nem mais, nem menos.
- Neutralidade (`R-NEUTRO`): a linha nova não cita ferramenta, banco, navegador ou projeto; fala de "teste de banco ou de navegador" e de "serviço no ar" em termos genéricos.
- Coerência com a skill: está na seção `## E2E`, junto da rodada longa. Reforça a regra de que teste que nunca falhou não prova nada (linha 62) e o parecer que cola comando e saída (linhas 58 e 75). Também não contradiz "os demais [navegadores] no CI" (linha 43), porque a saída do CI vale como a saída citada. "Devolve o item como pendente" bate com o uso de `pendente` nos pareceres (`R-REVIEW`). Nada na skill autoriza aprovar teste pulado.
- Testes afetados, rodados na raiz: `tests.test_clareza tests.test_qa_lote_l09 tests.test_aq1_texto tests.test_textos_034`, Ran 28 tests, OK. A suíte inteira roda no CI.
- Tamanho (H1): 0 linhas de código e um comportamento. O commit segue Conventional Commits em português e cita a etapa. O nome do fragmento bate com a branch.
- ci: db66fffe0a4eb37c7a4c562efab60893e30ff19f verde via 693d3f4e9490c7f2810e25fd3625a67a35355587

## Parecer
Aprovado. A regra é neutra e cabe na seção E2E sem contradizer o resto da skill de QA. O pedido sai completo com a parte de UX que já estava na develop.
