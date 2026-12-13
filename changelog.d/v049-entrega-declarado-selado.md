### Corrigido
- A forma antiga do `forge-check entrega` (sem `--brief`), na etapa `codigo`, acha o brief selado da branch com o Base e o Base-sha passados e confere o escopo pelo declarado: o arquivo fora reprova (`escopo: fora do declarado no brief`); o brief com outro Base-sha não declara (E1.1742).
