---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-brief-nao-selado
commit: 74b9a6261e1fcc979f2c89199147459e6bd50761
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (brief sem selo no `entrega --brief`, PR 1434)

Etapa E1.1876, brief v049-tech-lead-1008, head 74b9a626, base 506a8c88. Primeira rodada. O autor fez a E1.1775 (PR-2, ataque X3 do desenho `entrega-sem-declarado-vira-confira`).

- ci: 74b9a6261e1fcc979f2c89199147459e6bd50761 verde

Contagem por severidade: 0 bloqueantes, 0 recomendados.

## Parecer
Aprovado. O patch líquido contra a `develop` (que o head já contém) tem 9 arquivos, +168 e -9. São cerca de 20 linhas de código em `bin/forge-check`, dentro do teto H1, e um comportamento só.

- Antes de começar: `gh pr view 1434 --json headRefOid` deu 74b9a626, o Revisar-sha.
- Comportamento: `uniao_de_briefs` recebe `selos` (os de `selos_do_pedido`, o mesmo leitor do `## Histórico` que o `brief selar` grava). O `--brief` cujo par `(rel, sha256 do bruto)` está fora dos selos reprova com `escopo: brief não selado` e sai da união. `sondas_no_corpus` pula o mesmo brief, porque a união já o reprova. O sha é calculado sobre os mesmos bytes que são lidos, então um brief editado depois do selo reprova. O `rel` sai de `caminho_de_brief` relativo à raiz que o achou, na forma `docs/briefs/<nome>.md`, que é a mesma do `BRIEF_SELADO`. Isso só aperta e não afrouxa nada.
- Testes: `tests/test_entrega_brief_nao_selado.py` tem 8 testes. Cobrem o forjado, o forjado ao lado do selado (fora da união), o selado e depois editado, a sonda do não selado, o controle da sonda selada, o brief de outra entrega e os dois controles verdes. Rodei aqui: `Ran 8 tests ... OK`. Os três testes antigos que usavam `--brief` sem selo agora selam o brief antes, sem mudar o que cobrem.
- Guardas do diff: há duas linhas novas de `if ... not in selos`, cada uma com o seu mutante em `tests/mutantes/v049-entrega-brief-nao-selado.json` (NS1, NS2). O M11 de `par-p1-sonda-no-corpus-2.json` foi realinhado à chamada nova, e o `de` dele aparece uma vez no head. O `forge-mutante` recusou rodar por causa da carga da máquina (load1/nproc 1.00, teto 0.75). Por isso apliquei cada troca à mão e rodei os testes declarados: NS1 morreu (3 falhas) e NS2 morreu (1 falha). Depois restaurei o arquivo.
- `bin/forge-testes`: o módulo novo entrou no mapa `FORGE_CHECK`.
- PR: tem critério de reversão, `## Sem teste` diz "Nenhum" e há fragmento em `changelog.d/`. Pelas regras de leitura do `praticas.md` que alcançam o diff, não há nada a apontar.
