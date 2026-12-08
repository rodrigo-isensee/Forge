---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-recibo-sem-contagem
commit: 4cdfaebdec9f16a76184bc5aa0f905c91e320899
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1339, E1.1059)

Rodada 1 no head `4cdfaebd`, base `0320e61a`. Delta de código: `hooks/recibo.py:24-26` (N = `\d+` ou `sem contagem` no `LINHA` e no `DO_CONTADOR`), uma linha do `MAPA` em `bin/forge-testes:232`, cinco testes novos em `tests/test_hook_recibo.py:352-404`, a spec `tests/mutantes/v049-recibo-sem-contagem.json` e o fragmento do changelog.

## Gatilhos
Gatilhos: controle do Forge (hook `recibo`, trava do dono em `hooks/`)

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Não afrouxa a trava; o que foi conferido no head:
- Comparação exata mantida: `hooks/recibo.py:118` compara a primeira linha da fala com a linha montada da saída real do contador (`linha_do_contador`, `:78-93`); o `sem contagem` só entra na esperada quando o próprio contador o imprime. Número inventado no lugar de `sem contagem`, `T` ou versão trocados voltam (`test_projeto_novo_numero_inventado_no_lugar_de_sem_contagem_volta`, 4 subcasos).
- Caso comum igual: projeto com contagem e fala com `sem contagem` volta, com e sem cartões (`test_caso_comum_com_n_nao_aceita_sem_contagem`); o atalho do quadro sem cartões (`:113-115`) exige `startswith` do prefixo esperado, então `sem contagem` não substitui um N numérico.
- Recibo antes do agente (`:109`) segue checando só a forma, como antes; a forma já aceitava qualquer número, então aceitar também `sem contagem` não abre caminho novo (o falsificador já tinha `0 de T`). A regex nova é alternância fixa, sem retrocesso explosivo; o número de grupos do `DO_CONTADOR` fica 3 (o `format` de `:92` segue certo).
- `bin/forge-testes:232`: só acrescenta `test_hook_recibo` aos testes que rodam quando `bin/forge-contador` muda; amplia a cobertura (o teste lê a saída real do contador) e não tira nada. Fora da lista do brief, mas aceitável e do lado seguro.
- Testes: `python3 -m unittest tests.test_hook_recibo` dá `Ran 58 tests ... OK` (`FORGE_SUITE_PROCS=1`); `bin/forge-mutante` com `tests/mutantes/v049-recibo-sem-contagem.json`: as duas guardas morrem (`morreu · hooks/recibo.py:26`, o N do `DO_CONTADOR`; `morreu · hooks/recibo.py:25`, o N do `LINHA`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do PR no head 18d890457fb78d21c93d7c188748e14468577418 (o revisado mais os pareceres de QA e review): todos os checks verdes, exceto `bateria (espera parecer)`, que só fecha depois dos pareceres. Ferramentas: `unittest` (só o módulo que o delta toca), `bin/forge-mutante`; varredura de segredo e de workflow não se aplicam (o delta não toca configuração, pipeline nem segredo).

ci: verde via 18d890457fb78d21c93d7c188748e14468577418
