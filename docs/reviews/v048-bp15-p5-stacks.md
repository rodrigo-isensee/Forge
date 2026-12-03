---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p5-stacks
commit: 31f63e3a654a0d661c14c67d7ddcd2e2677ddaab
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (BP15 P5, seção Entrega nas stacks; E14.1220, revalidação da volta 1)

- ci: 31f63e3a654a0d661c14c67d7ddcd2e2677ddaab verde

Delta lido (H3): `forge-check parecer delta docs/reviews/v048-bp15-p5-stacks.md`, intervalo `e59b6164..31f63e3a`, 4 arquivos no domínio: `changelog.d/v048-bp15-p5-stacks.md`, `stacks/node-react/pronto.md`, `stacks/python/pronto.md`, `tests/test_stacks_entrega.py`. Nada fora do delta foi relido.

## Achados
- A3 (recomendado) tests/test_stacks_entrega.py:21 · "amplitude" na lista HOSPEDADOS é também palavra comum do português; a busca por substring reprovaria uma seção legítima que a use. Cartão: casar o termo com fronteira de palavra ou trocar pelo nome composto do serviço.

## Parecer
Aprovado. Os dois achados da 1.ª rodada foram tratados:

- A1 (provedor hospedado sem URL): tratado. `HOSPEDADOS` (linha 21) e a checagem por termo em `problemas` barram o nome do serviço sem endereço; teste `test_servico_hospedado_sem_endereco_reprova`. Sonda: "Datadog" inserido na linha `- Uso:` de `stacks/node-react/pronto.md` deixa o teste vermelho com "serviço hospedado 'datadog' na seção" (revertido).
- A2 ("uso" fraco): tratado. A linha `- Uso:` exige `CAMPOS_USO` (evento, funcao, resultado, duracao, versao, dia, de `uso.md`), "log próprio", "sem hora do envelope" e "requisição"; `test_uso_sem_campo_permitido_reprova` cobre cada campo por subteste. Sonda: "num log próprio" trocado por "pelo logger" em `stacks/python/pronto.md` deixa o teste vermelho (revertido).

O resto do delta atende os achados da segurança e do QA: a flag aceita só os valores esperados e devolve o padrão com aviso; o evento vai a um log próprio (pino `base: null, timestamp: false`; `logging.getLogger("uso")` com `propagate = False`), sem hora do envelope nem id da requisição; o teste de fronteira do teto (`test_no_teto_passa`) existe. O changelog acompanha. Continua neutro (R-NEUTRO, ADR 0001: nomes de biblioteca só em `stacks/`), sem serviço hospedado nem URL (R-CUSTO). Guardas: só o teste mudou, sem código de controle, então não há mutante a declarar. Tamanho dentro do teto H1. Teste: `python3 -I tests/test_stacks_entrega.py` 19 OK. CI: `gh pr checks 1121` no head 31f63e3a, com todos os checks concluídos verdes e só `bateria (espera parecer)` pendente.
