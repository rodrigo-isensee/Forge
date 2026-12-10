---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-cobertura-preparo
commit: 3039340bf5d9d83e96468014edc387264b895610
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049-cobertura-preparo (E1.1394, PR 1385)

Diff `261ce0da..3039340b`: `bin/forge-mutante` (`inicios_das_linhas`, `intervalo`, `nos_de_condicao`, `condicoes` com a árvore recebida, `folhas` iterativa, `descontar_editadas` devolvendo os pares, teto pela soma dos operandos), o MAPA de `bin/forge-testes`, `tests/test_cobertura_por_operando.py`, a spec `tests/mutantes/v049-cobertura-preparo.json`, o M61 de `tests/mutantes/guarda-sem-mutante-9.json` e o fragmento do changelog. Sem workflow, dependência nem segredo. Referência: ataques E1.1366 (corte P1a sem crédito).

## Gatilhos
Gatilhos: controle do Forge que decide o veredito do `--cobertura` e da catraca (`bin/forge-mutante`).

## Ataques
- **O P1a credita operando?** Não. `folhas` só é chamada no teto (`bin/forge-mutante:804`); os pares que `descontar_editadas` agora devolve (`:788`) são descartados na única chamada (`:810`); `catraca.py` e `forge-check` não chamam nenhuma peça nova. O corte é o que os ataques E1.1366 aceitaram: sem crédito por operando antes das travas do A1, A1b e A6.
- **O veredito muda abaixo de 5000 operandos?** Não. Cada condição tem ao menos uma folha, então a soma dos operandos é maior ou igual ao número de condições: todo arquivo que o teto velho recusava segue recusado, e abaixo de 5000 operandos nenhum dos dois recusa. `condicoes` ordena por `(lineno, col_offset)` (`:653`) em vez do byte inicial; como `col_offset` é em bytes da linha, a ordem é a mesma, com o sort estável. Sonda diferencial (velho × novo) nos 525 arquivos de código do repositório: `condicoes` e `analisar` iguais em todos, nenhum acima do teto. Acima de 5000 operandos com até 5000 condições o veredito passa a 2 (entrada inválida): falha fechada, coberta por `test_soma_de_operandos_acima_do_teto_sai_2` (5001 sai 2, 5000 é guarda).
- **O M61 trocado guarda o mesmo?** Sim. O `de` antigo sumiu do código; o novo `max(sum(len(folhas(c))` aparece uma vez (`:804`) e o `para` `min(...)` segue válido. Em `test_tetos_do_diff_e_das_condicoes_dizem_qual_e_sao_2` a base é vazia e o head tem 2 condições com teto 1: com `min` o lado vazio dá 0 e não recusa, então o teste morre. Mutação oficial (`mutante-1385-b.log`, rev 3039340bf5d9): M61 morreu em `bin/forge-mutante:804`; M1-M4 da spec nova morreram (`-a.log`).
- **Custo e entrada hostil:** `folhas` é iterativa (sem estouro de pilha) e linear nos nós; o texto já passou pelo teto de 1 MiB por arquivo e pelo `ast.parse`, que agora roda uma vez por lado. Sem execução de código, subprocesso, `git -C` nem curinga novos.

Rodei `tests.test_cobertura_por_operando` no 3039340b: 2 testes OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 3039340b todo verde (suíte 1-10, bateria, catraca, instalação, teto de pulados, árvore já provada); os pulados são os jobs de push na develop.
- ci: 3039340bf5d9d83e96468014edc387264b895610 verde

Ferramentas: leitura estática do diff, sonda diferencial local (biblioteca padrão, `python3 -I`) e o unittest novo. Sem varredura de segredo nem de dependência, porque o diff não traz segredo, dependência nem workflow.
