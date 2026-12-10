---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-testes-corte-barato
commit: 4951794e77e62cb895eb734df1bbe8df02c7bd62
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (FORGE-TESTES-AFETADOS-DEIXA-DE-FORA-TESTE-BARATO, PR 1325)

Etapa E1.991, brief v049-tech-lead-564, head 4951794e, base 02765407. Primeira rodada.

- ci: 4951794e77e62cb895eb734df1bbe8df02c7bd62 verde

## Achados
- A1 (recomendado) bin/forge-testes:768 · o gatilho só olha bin/, hooks/ e scripts/; o defeito do #1132 morava em tests/test_vigiar_ci.py e só seria pego porque o mesmo diff tocava bin/forge-vigiar-ci. Diff só em tests/test_*.py com git cru e plano acima do limite segue sem o test_ambiente_git; avaliar incluir tests/ no gatilho.

## Parecer
Aprovado. Faz o que o cartão pede, nem mais nem menos: `roda_git()` e uma linha no fim do `corte_local`, depois da regra do MAPA, com o `BARATOS_DO_GIT` registrando o custo; o conjunto (`plano.update`) não duplica o módulo que já está no diff (ataque 3).

Pontos que o brief mandou conferir:
- **O gatilho cobre o #1132?** Sim, nesse caso: o PR 1132 tocou `bin/forge-vigiar-ci` e `bin/forge_estado.py`, e a regex do `RODA_GIT` casa nos dois (conferido nesta cópia). A lacuna geral (diff só em tests/) vai no A1, como recomendado: o cartão especifica bin/, hooks/ e scripts/.
- **O custo vale?** Uns 55 s (21 s da LeituraEstatica) só quando o plano passa do limite de 1000 e o diff roda git; a regex casa em 71 dos 113 arquivos de bin/, hooks/ e scripts/, então quase todo diff de código grande paga os 55 s. É menos que uma volta de CI (cada parte da suíte leva de 3 a 6 min) e o #1132 mostra que o defeito escapou; vale. Entra depois da regra, sem tirar vaga dela (ataque 5); o plano pode passar do limite em até 20 testes, como o núcleo já pode.
- **Arquivo de controle:** guardas novas em bin/forge-testes:768, 771 e 788-789, cada uma com mutante declarado em `tests/mutantes/v049-testes-corte-barato.json` e teste do ramo de falha por comportamento; o teste do comando limpa o ambiente (`GIT_`, `PYTHON`, `FORGE_`), usa `sem_manutencao` e chama o Python com `-I`.
- **Ordem:** o PR só entra depois da 0.49.3 na main (brief); este parecer não muda isso.

Tamanho: uns 20 linhas de código em `bin/forge-testes`, dentro do teto H1. Dois commits, Conventional Commits em português; fragmento em `changelog.d/` no formato.

Provas rodadas nesta cópia (`/root/.forge-contrib/wt/v049-testes-corte-barato-tech-lead-2`, FORGE_SUITE_PROCS=1):
- `python3 -m unittest tests.test_forge_testes_corte_barato`: 9 OK em 0,2 s; `tests.test_afetados_catraca_custo.LimiteLocal`: 3 OK.
- `bin/forge-mutante tests/mutantes/v049-testes-corte-barato.json`: os 5 mortos (o do `except` de bin/forge-testes:771 por erro do teste sob o mutante, que passa sem ele).
- `bin/forge-mutante --cobertura --base 02765407`: as linhas 768, 788 e 789 cobertas pela spec; nenhuma condição do diff sem mutante.
- `bin/forge-testes --afetados --listar bin/forge-fechar`: plano de 2034 cortado em 996 testes, com `test_ambiente_git` no dirigido.
- CI do head: `gh pr checks 1325` todo verde fora `bateria (espera parecer)`, pendente pelo parecer, como esperado.
