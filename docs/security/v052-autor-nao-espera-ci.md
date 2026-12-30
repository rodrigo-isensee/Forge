---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-autor-nao-espera-ci
commit: b0c3f0323c3d9d64126ee259cba4cec7668aa675
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052 E900.1266, PR 2028 (o autor entrega sem esperar o CI)

Lido nesta volta: só o delta de `8443b479d2476d6f1cb739f8795cf9f1da75fd3c` a `b0c3f0323c3d9d64126ee259cba4cec7668aa675` (1 arquivo, `tests/test_forge.py`, um teste). O resto do diff foi lido na rodada anterior, sem achado de desenho: nenhum caminho aceita o CI pendente.

- ci: b0c3f0323c3d9d64126ee259cba4cec7668aa675 verde

Lido por `gh pr checks 2028`: as dez partes da suíte, a mutação, a instalação e o teto de pulados passaram; pendente só a espera do rótulo.

Gatilhos: controles do Forge (`bin/forge-check`, em `PROTEGIDOS` de `tests/catraca.py`)

afrouxamento real: não. O delta só troca a busca por posição pela busca por texto num teste; nenhum controle muda.

## Achados

## Sondas

## Detalhe dos achados
**A1 fechado** no commit `b0c3f0323c3d9d64126ee259cba4cec7668aa675`, sem enfraquecer o teste (`tests/test_forge.py:8511-8517`):

- a linha do cache é achada pelo mesmo texto que a asserção antiga exigia, e agora tem de existir exatamente uma vez;
- a sonda entra no mesmo lugar, logo depois dessa linha, com o mesmo conteúdo;
- a asserção final, que exige pegar a sonda uma vez, não mudou.

Testes do diff nesta cópia, no head: `tests.test_forge.TmpdirComRecuo`, 3 testes, e `tests/test_brief_prova_possivel.py`, 14 testes; todos passaram. Suíte e mutação: as do CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, os dois testes acima e `gh pr checks`. Nenhuma varredura de segredo ou de dependência foi rodada à parte: o delta só toca um teste.
