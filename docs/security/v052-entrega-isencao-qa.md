---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-isencao-qa
commit: 75740393653a62fbf3d10e266d32bbd12777299f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052-entrega-isencao-qa (PR 1978, E900.901)

O `forge-check pr` deixa de imprimir uma frase de isenção calculada à parte da classe da entrega. Saem duas funções e os dois `if` que só imprimiam. Nenhuma exigência mudou.

- ci: 75740393653a62fbf3d10e266d32bbd12777299f verde
- afrouxamento real: não. As condições apagadas só decidiam imprimir um aviso no stderr; não somavam violação nem mudavam o código de saída. Quem exige o QA é a classe da entrega, que o diff não toca.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`)

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido:
- **Recusas:** `isencoes_do_diff` e `isencoes_da_entrega` só eram chamadas, na base, pelos dois `if` do `pr_da_cli`, cujo corpo era um `print` no stderr. Os retornos da função (`bin/forge-check:1929` a `bin/forge-check:1948`) têm as mesmas parcelas de antes: pareceres, conferência do head, tamanho e checks.
- **Quem decide:** `exigidos_do_pr` (`bin/forge-check:2245`) usa `classe_da_entrega`, os gatilhos e os três pareceres da catraca; nenhum deles lia as funções removidas. `MD_DE_CONTROLE`, `PARECERES_DA_CLASSE` e `classe_das_mudancas` seguem iguais. Git ilegível continua dando a classe C.
- **Quem lê a saída:** o hook `parecer` chama o `cmd_pr` e lê a lista de violações (`hooks/parecer.py:992`), não o texto do aviso. O `forge-fechar` decide pelo código de saída e pelo stdout; no stderr só filtra o aviso da suíte (`bin/forge-fechar:2965`). A busca no repositório não achou outro uso das funções, nem quem dependa da frase.
- **Condições a menos:** são três, a da regra morta e as duas chamadas dela, as mesmas declaradas em `isentas` de `tests/mutantes/v052-entrega-isencao-qa.json`.
- **Testes:** as asserções sobre a função removida passaram para `classe_das_mudancas` com `pareceres_exigidos`, que é o caminho que decide. O caso novo prova que um `.md` em `hooks/` exige o QA e não recebe a frase, com `--base` e sem. O simulacro retirado de `tests/test_pre_envio_brief.py` era da função que saiu.
- **Documentação:** `docs/hooks.md:12` passa a citar a classe da entrega; os casos que exigem os dois pareceres seguem listados.
- **Execução local:** `tests/test_isencoes.py` e `tests/test_pre_envio_brief.py`, 46 testes verdes. Suíte e mutação: as do CI.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, busca de usos na base e no head e os dois módulos de teste. Varredura de segredos local não rodou; o diff não traz credencial, pela leitura.
