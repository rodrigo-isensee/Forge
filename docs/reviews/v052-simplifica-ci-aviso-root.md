---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-simplifica-ci-aviso-root
commit: df3ea9f577aadaab383b0a0d3474388a841000c7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v052, aviso na rodada local de root (E900.607, PR 1929)

## Achados
- A1 (recomendado) bin/forge-testes:1706 · A mensagem diz o limite (falha de permissão não aparece) e onde ela aparece (o CI, sem root), mas deixa a ação implícita. Sugestão: terminar com "confira no CI o teste que depende de permissão".

## Parecer
Aprovado, com uma recomendação que não devolve a entrega.

afrouxamento real: não. Nenhum teste, guarda, limite ou código de saída muda; entra só uma linha no stderr. O plano e a seleção de testes são os mesmos.

**1. O aviso sai uma vez só e nunca no `--listar`?** Sim. Há uma chamada só, depois do retorno do `--listar` e antes da rodada. A completa passa ao pre-push por `execv`, que roda a suíte sem voltar ao `forge-testes`. Sem nada a rodar, a ferramenta retorna antes e não avisa.

**2. Alguma ferramenta que lê a saída quebra?** Não, pela leitura de quem a chama:
- `.githooks/pre-push` e `bin/forge-mutante` leem o plano pelo `--listar`, que não avisa.
- `scripts/conferir-reversao.py` lê o plano pelo `--listar` e, da rodada, só o código de saída.
- `bin/forge_pronto.py` decide pelo código de saída; o texto só é mostrado quando a checagem não sai 0.
- Em `tests/test_testes_tocados.py`, os dois testes que proíbem a palavra "aviso" no stderr usam `--registros`, que retorna antes do aviso.

**3. A mensagem diz o que fazer?** Em parte: ver A1.

**4. Os testes provam o comportamento?** Sim. Eles rodam a ferramenta de verdade com o uid injetado e cobrem root, outro uid, os dois sinais de CI, `--listar`, a completa e a igualdade do stdout e do código de saída. Os cinco mutantes de `tests/mutantes/v052-simplifica-ci-aviso-root.json` cobrem a condição, os dois sinais e a posição da chamada.

**Teste rodado aqui:** `tests.test_forge_testes_aviso_root`, 6 testes, OK.

**Não verificado:** a saída de cada mutante no log do CI; li só o resultado do job. Os outros testes que chamam o `forge-testes` não rodaram aqui como root; conferi pela leitura das asserções sobre o stderr nos módulos que mais o exercitam. `--texto`, `--versoes` e `--vermelho` ficam sem o aviso, como o PR declara.

- ci: df3ea9f577aadaab383b0a0d3474388a841000c7 verde
