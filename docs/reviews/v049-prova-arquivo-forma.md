---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-prova-arquivo-forma
commit: 89d3fa3cb8b540c479cbf0ae1359b5cec570e69e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049, prova de arquivo fora da forma (E1.4087, PR 1829)

Revalidação. Lido só o delta de e67fa1efbeda030eaadf494a3270845b3f2639d2 até o `commit:`: `bin/forge-check`, o fragmento do changelog, as duas specs de mutação e o teste. Para a pergunta sobre afrouxamento, lido também o diff de `bin/forge-check` contra a `develop`. Revisor sem autoria no código.

## Sondas

## Parecer
Aprovado, sem achado aberto.

1. **O A2 fechou.** O selo recusa a prova com tipo que não abre a linha, em qualquer tipo de prova, e ensina a forma. A entrega voltou a ler a linha como a `develop` lê, então o brief já selado segue conferido.
2. **A recusa da segunda prova na mesma linha fica.** Nenhuma ponta a lia, na `develop` também não: ela parecia conferida e não era. O custo é recusar a linha válida que cita outra prova com o tipo entre parênteses; a saída é citar só `PQ-n`, que segue livre. Nos 16194 briefs gravados, nenhuma linha cai nessa recusa.
3. **O PR inteiro afrouxa algum controle? Não.** Comparadas a `develop` (91917c8cd01416cb86b49a5623bd14e5f0d0a895) e o `commit:` em 1800 linhas geradas, com marcadores, tipos e comandos variados: nenhuma que a `develop` reprova passa a ser aceita, nem no selo nem na entrega. Nenhuma prova de arquivo ausente passou nas duas pontas. No código, o laço da entrega é o da `develop`, e a conferência do arquivo só ganhou recusas.
4. **Testes.** `python3 -m unittest tests.test_prova_arquivo_forma`: 15 testes, OK. O teste que prendia o comportamento frouxo saiu, e as duas specs de `tests/mutantes/` declaram os ramos novos. Os dois checks de mutação do diff, um por spec, estão verdes no CI; o registro deles não foi lido aqui.

CI do PR lido com `gh pr checks 1829`: verde fora os checks que esperam o parecer ou o rótulo.

- ci: 89d3fa3cb8b540c479cbf0ae1359b5cec570e69e verde
