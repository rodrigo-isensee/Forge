---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-afetados-varreduras
commit: d65fbc2e708da68419a7123c6cb7bbb22853866a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2017, PR 1460, E1.1990: as classes de varredura no plano do forge-testes)

## Achados
- A1 (recomendado) tests/test_testes_tocados.py:988 · `contar_testes(["test_reval_delta.Guarda"]) == 2` amarra o teste ao número atual de testes de outra classe: quem acrescentar um teste à Guarda quebra este. Compare com a contagem lida da própria classe (ast) ou use uma classe de fixture na raiz temporária.

## Parecer
Aprovado. Head d65fbc2e confere com `gh pr view 1460 --json headRefOid`; um commit só sobre a Base-sha a516d1ea.

- ci: d65fbc2e708da68419a7123c6cb7bbb22853866a verde
- suíte: rc=0 módulos=test_testes_tocados.VarredurasNoPlano,test_testes_tocados.VarredurasNaExecucao,test_testes_tocados.TravaDoForgeTestes,test_afetados_catraca_custo.PeloComando (Ran 20 tests, OK)

- Checklist: faz o que o E1.1990 pede. `varreduras()` entra nos três pontos do plano (`planejar` do `--listar`, `planejar_afetados` e `corte_local`), só com diff em `tests/*.py` ou `tests/mutantes/*.json` (o `fullmatch` exclui subpasta como `tests/evals/`), sem a classe quando o módulo inteiro já está no plano e sem ela quando o módulo não existe. `contar_testes` passa a contar só a classe pedida. Os consumidores do plano seguem compatíveis: o `PLANO_DIRIGIDO` do `forge-mutante` aceita o nome com classe, e `modulos_candidatos` casa `test_x.Classe`; o `pre-push` lê só o prefixo da linha.
- Execução em série das classes depois dos módulos: correta e necessária. O `suite-partes` só aceita módulo; mandar as classes ao `unittest` num segundo comando mantém o paralelo dos módulos, e `next((c for c in codigos if c), 0)` reprova com o primeiro vermelho, inclusive sinal (código negativo). Os dois grupos rodam mesmo com o primeiro vermelho, o que só custa as 4 classes estáticas.
- M20/M23 realinhados em `v048-afetados-catraca-custo-3.json`: corretos. A condição `modo == "completo" or modulos` some porque a lista de comandos fica vazia exatamente quando ela era falsa (dirigido só com a catraca); a isenção na spec -2 diz isso, e a `--cobertura` a lista como `isenta · bin/forge-testes:1665(base)`. M20 (`if True` no filtro dos grupos) e M23 (completa sem comando) morrem; o M23 morre pelo `IndexError` em `comandos[0]` com `-k`, que ainda reprova o teste.
- Mutação (`bin/forge-mutante --processos 1`, rev d65fbc2e): as duas specs do item, M1 a M11 (10 mutantes), morreram, rc=0; `--ids M20,M23` na spec v048-afetados-catraca-custo-3, os dois morreram, rc=0. `--cobertura --base a516d1ea`: toda guarda mudada coberta ou isenta com motivo, rc=0.
- Testes: os ramos de falha são de comportamento (diff só de docs/ sem as classes; subprocesso com `-I` e `AMBIENTE` limpo que prova a classe rodando pelo unittest depois do módulo em paralelo, reprovando, e sem a outra classe do mesmo módulo).
- Tamanho (H1): cerca de 32 linhas de código em `bin/forge-testes`, um comportamento.
- `docs/engineering/praticas.md`: as regras "leitura" que alcançam o diff (nomes, tamanho, duplicação; regras com ID) foram lidas; o `VARREDURAS` repetido no teste é independente de propósito (o teste não confia na lista do script).
- Entregar contra os commits: código, testes, as duas specs, o realinhamento e o fragmento `changelog.d/v049-afetados-varreduras.md` estão em d65fbc2e; nenhum item pendente.
- A1 não bloqueia (não há defeito hoje); vira cartão depois do merge (R-REVIEW).
