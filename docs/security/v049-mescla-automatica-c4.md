---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c4
commit: c0e9406db556f1a5170e4775be790397a81102eb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-19
---
# Review de segurança: v049 (E1.2947), PR 1599, revalidação

Volta da E1.2944 sobre o parecer reprovado no `4d45642f`. Delta lido (`forge-check parecer delta`, `4d45642f..c0e9406d`): no domínio, só `tests/test_fechar_automatico.py` (comentário de uma linha e o caminho do subTest); fora dele, as três specs de `tests/mutantes/` (lidas porque o A1 era delas). `bin/forge-fechar` não mudou.

- ci: c0e9406db556f1a5170e4775be790397a81102eb verde
- afrouxamento real: não. O delta não toca código executável: troca duas âncoras de spec para o texto atual da fonte, troca um caminho de teste e declara equivalente uma guarda inalcançável. Nenhuma guarda some da fonte nem da prova.

Gatilhos: portão de merge (mescla automática da develop), código executado fora do sandbox (`bin/forge-fechar`).

## Achados anteriores
- A1 (bloqueante): corrigido. `tests/mutantes/v049-merge-esperar-pareceres.json` ancora a guarda de ancestralidade no texto novo (`bin/forge-fechar:2467`, `$nome_de`) e `tests/mutantes/v049-mescla-automatica-c3-2.json` ancora os três cortes de pasta no laço do `parecer_aprovado_puro` (`:2749`); cada âncora é única na fonte (grep: 1 ocorrência). O laço do `parecer_herda_so_parecer` (`:2750`) já tem o seu mutante em `tests/mutantes/v049-mescla-automatica-c4.json`. Jobs de mutação das três specs verdes no CI do `c0e9406d`.
- A2 (bloqueante): corrigido de outro jeito, aceito. O subTest troca `README.md` por `docs/x.md` (`tests/test_fechar_automatico.py:473`): segue arquivo fora da pasta de parecer, que o case de `bin/forge-fechar:2473-2477` recusa, e o teste não perde poder. `tests.test_reval_delta` verde.
- A3 do QA (mutante do `die` de `bin/forge-fechar:2718` declarado equivalente): aceito. O valor vem só de `commits_pareceres`, zerado em `:2748` e preenchido em `:2710` depois do regex de 40 hex de `:2709`, que morre antes; o laço de `:2750` usa as mesmas três pastas do de `:2749`, então cada pasta tem exatamente uma linha guardada. A guarda é inalcançável pelo CLI. Mesmo com o mutante, `so_commits_de_parecer` com `de` vazio cai no `merge-base --is-ancestor` de `:2467` e morre: falha fechada.
- A3 do review (comentário do teste de `aceites/`): corrigido, só texto; o comportamento provado (`tests/test_fechar_automatico.py:465-470`) não mudou.

## Riscos aceitos e ferramentas
Nenhum risco aceito; o residual da conta única (AT7, ADR 0019) segue o já registrado. Ferramentas: leitura do delta e das specs, `python3 -m unittest tests.test_forge_mutante.ConferirTodas tests.test_reval_delta` no `c0e9406d` (22 testes, OK), o CI do PR (todos os jobs verdes). Não usadas: `gitleaks`, `osv-scanner`, `zizmor` (sem workflow, dependência nem segredo no delta).
