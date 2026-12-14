---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-sobre-s1
commit: ef7853a4e9df704111a58525ccbeccda2b471372
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1937, PR 1440, GERADOR-BRIEF-SOBRE-BRANCH S-1, E1.1801)

Revalidação (2.ª rodada) no head `ef7853a4`, só o delta desde o parecer anterior (`dee9a66b`, aprovado, E1.1857). `gh pr view 1440 --json headRefOid` = `ef7853a4`. Classe C (`bin/forge-check` protegido, `bin/forge-testes`).

Contagem por severidade: bloqueante 0, recomendado 2 (os da 1.ª rodada, sem mudança; nenhum novo no delta).

## Escopo lido
Delta lido: `forge-check parecer delta docs/reviews/v049-brief-sobre-s1.md`, intervalo `dee9a66b..ef7853a4`, no domínio `bin/forge-check` e `bin/forge-testes`. O que o delta mostra veio da develop (merges `53736035` e `ef7853a4`, este da `20f18744`, sem rebase): o X3 (`uniao_de_briefs` e `sondas_no_corpus` com `selos`, v049 E1.1775) e entradas de mapa de outros itens, fora do mérito deste PR.

- Resolução à mão: uma linha em `bin/forge-testes` (tupla `FORGE_CHECK`). Mantém a linha da develop inteira (com `test_entrega_brief_nao_selado`) e acrescenta só `test_brief_sobre` depois de `test_publicar_sonda_s1`. Nada da develop se perdeu.
- Patch do PR igual ao aprovado: `git diff 506a8c88 dee9a66b` contra `git diff 20f18744 ef7853a4` em `bin/`, `changelog.d/` e `tests/` difere só nas linhas de contexto da tupla (a linha da develop agora traz `test_entrega_brief_nao_selado` e `test_pq_sem_variavel_skills`). `git diff --stat 20f18744 ef7853a4`: 9 arquivos, os 6 aprovados mais os 3 pareceres.
- Interação com o X3: o S-1 fica em `avaliar_brief` (`reprova_do_sobre`), o X3 em `uniao_de_briefs` e `sondas_no_corpus`; funções separadas, sem estado em comum.
- Seleção: `bin/forge-testes --listar bin/forge-check` inclui `test_brief_sobre`, `test_entrega_brief_nao_selado` e `test_publicar_sonda_s1`.

## Achados
- A1 (recomendado) tests/test_brief_sobre.py:162 · test_sobre_sem_origin_da_base_reprova confere só a linha do motivo, não o rc 1 do selar, como os outros casos de reprova; acrescentar o assertEqual(rc, 1)
- A2 (recomendado) bin/forge-check:11354 · com Etapa: ausente o motivo imprime "não em None"; trocar por "sem Etapa:" deixa a mensagem legível

## Verificação
- ci: ef7853a4e9df704111a58525ccbeccda2b471372 verde
- Run 49179752240 (CI) no `ef7853a4`: suíte 10/10, bateria (passos), bateria (pareceres), verificações longas, python 3.14, instalação, teto de pulados e `bateria (suíte verde, falta parecer)` `pass`; catraca 49181781091 `pass`. Só `bateria (espera parecer)` pendente, à espera deste parecer.
- Testes afetados pela resolução, de `tests/` com ambiente limpo: `python3 -m unittest test_brief_sobre test_entrega_brief_nao_selado`: `Ran 21 tests ... OK`.
- Mutantes: o código do PR não mudou desde o `dee9a66b` (os 11 mutantes das duas specs morreram na 1.ª rodada); a resolução não toca guarda.

## Parecer
Aprovado. O merge da develop resolve o único conflito em `bin/forge-testes` somando o módulo do PR à linha da develop, sem perder nenhum outro; o patch do PR contra a develop é o aprovado no `dee9a66b`. Os dois recomendados viram cartão depois do merge. CI do head verde.
