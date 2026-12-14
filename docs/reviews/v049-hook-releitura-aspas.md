---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-hook-releitura-aspas
commit: f6aca3d686ec127ec521e83d147d257411d97e81
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (releitura das aspas de fora no hook conformidade, PR 1441)

Etapa E1.1904, brief v049-tech-lead-1018, head f6aca3d6. Esta é uma revalidação e cobre só o delta desde 6ec29155. Contagem por severidade: 0 bloqueantes, 0 recomendados.

- ci: f6aca3d686ec127ec521e83d147d257411d97e81 verde

## Parecer
Aprovado. O primeiro passo foi conferir o head: `gh pr view 1441 --json headRefOid` deu f6aca3d6, que é o Revisar-sha. Depois do 6ec29155 entraram só dois commits do autor, a correção 4fc60e0a e a medida 6a26378d, e o merge da develop f6aca3d6.

- Delta lido: a saída de `forge-check parecer delta docs/reviews/v049-hook-releitura-aspas.md` (6ec29155..f6aca3d6, sem o que veio da base) traz 9 arquivos no domínio. São eles: `bin/forge-testes`, o fragmento em `changelog.d/`, `hooks/conformidade.py`, `tests/apoio_volta_unica.py`, as três specs de mutante, `tests/provas/v0479-corpus-custo.md` e `tests/test_hook_releitura_aspas.py`.
- Hook (hooks/conformidade.py:687 e :2932): a troca por `_` passa a pegar também a `"` de fora dos `$(…)`, e a releitura passa a rodar quando a palavra tem `"`. A mudança só soma: a releitura antiga fica no lugar e a nova só roda se a forma trocada difere. Ela não libera nada que antes era recusado. O A1 da segurança e as sondas S1 a S4 entraram em `ESCONDIDOS`. Um caso legítimo com `\"` e `$(true)` entrou em `LEGITIMOS`. A docstring ficou em dia.
- Teto do corpus: as contas batem. O CI mediu 7176727 (run 49159242212, parte 3/10, tmp a 3 níveis). Menos os 460 passos do nível a mais, isso dá 7176267, que é 7175053 + 1214. Os 1214 passos são +0,017% sobre o teto anterior. Sobre a base 7150166, o total fica em +26101, ou +0,365%, dentro da alçada de +0,5% das ordens do dono. Os subprocessos não mudaram (6816). O valor em `tests/apoio_volta_unica.py` (`interpretador: 7176267`) é igual ao da prova em `tests/provas/v0479-corpus-custo.md`, seção "HOOK-RELEITURA-ASPA-DUPLA". A parte 3/10 está verde no head.
- Conflito em `RODAM_OS_HOOKS` (bin/forge-testes:212): conferi com `git show --cc f6aca3d6`. A resolução junta as duas listas, com o `test_pq_sem_variavel_skills` da develop e o `test_hook_releitura_aspas` da branch, sem duplicar nem perder nenhum item. Contra a develop 77207233, o arquivo difere só por `test_hook_releitura_aspas`, como antes do merge.
- Teste: `python3 -m unittest tests.test_hook_releitura_aspas` rodou 14 testes, OK.
- Mutantes da volta: rodei `bin/forge-mutante tests/mutantes/v049-hook-releitura-aspas-3.json` no f6aca3d6, com rc=0 e RA25 e RA26 mortos. Os três mutantes reescritos nas outras specs, RA2, RA9 e RA16, eu rodei à mão, porque o `forge-mutante` recusou a spec -2 por carga da máquina. Usei `PYTHONDONTWRITEBYTECODE=1` e os testes declarados de cada um, e os três morreram. Rodei também um controle sem a mutação, que deu OK.
- Tamanho (H1): no delta, cerca de 3 linhas de código no hook e 2 no `bin/forge-testes`. Somadas à 1.ª rodada, o item segue bem abaixo do teto, com um comportamento só.
