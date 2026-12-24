---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-4
commit: 69e89a75e77cbc42f48d4a59efa9170d944e8cb2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-diario-mutantes-4 (PR 1720, E1.3881)

## Parecer
Aprovado, sem achados. O diff só toca `tests/` e o fragmento do changelog; nenhum hook nem script muda.

afrouxamento real: não. Nenhuma asserção, fixture, mutante ou mínimo saiu. As quatro citações trocadas em `tests/mutantes/v0434-integracao-5.json` ficaram mais estreitas, mas os quatro mutantes seguem declarados e morrem com o teste novo; o módulo `tests.test_hooks` continua inteiro na suíte.

**O teste curto cobre o que as quatro specs provavam com o módulo inteiro?** Sim, para as quatro guardas declaradas. O job de mutação do CI neste head deu "morreu" para as quatro, sem erro de teste:
- `hooks/conformidade.py:1990` (o corte no `--`): fixture do caminho `--amend` depois do traço, que deve passar.
- `hooks/conformidade.py:1991` (o prefixo de `--amend`): fixtures da opção inteira e da abreviada, que devem ser recusadas.
- `hooks/conformidade.py:3840` (a recusa do commit já enviado): as mesmas, mais a do commit local, que deve passar.
- `hooks/conformidade.py:3862` (o HEAD está no remoto): o par enviado e local.

`test_fixtures_do_amend` seleciona pelo prefixo da descrição e exige ao menos 5 fixtures, que são exatamente as que existem com esse prefixo; se uma sumir ou perder o prefixo, o teste cai. As outras duas fixtures de emenda (`n5-commit-amend-*`) ficam fora do teste curto e seguem na suíte.

Limite que já existia e o diff não muda: nenhuma das 5 fixtures exercita o git que falha em `ja_enviado` (o lado `bool(cod)`), nem a spec declara mutante só para ele.

**Asserção nova em `tests/test_conformidade_verde.py`:** chega ao ramo de erro interno de `prova_fora_de_projeto` (`hooks/conformidade.py:5430`). `decidir` é trocado por um erro injetado, e `assert_called_once` prova que a chamada passou por ele. O par é bom: com outro arquivo no `notebook_path` passa, com a prova da suíte recusa. Pela leitura, sem o `notebook_path` o alvo vira `None`, nada é recusado e a segunda asserção cai. Isso foi lido, não executado: a spec `fix-037-uniao-seg` não está no diff, então o CI deste PR não roda esse mutante; quem confirma é a rodada diária, como o PR declara.

Executado aqui: os dois testes tocados pelo diff, verdes em 13,7 s (`Ran 2 tests`, `OK`). Suíte e mutação, só pelo CI.

- ci: 69e89a75e77cbc42f48d4a59efa9170d944e8cb2 verde
