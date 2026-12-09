---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-release-pedido-janela
commit: d0ca7cf8e6a91ccf4bed7b26075897de9db3a736
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (E1.1168, PR 1361, RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA fatia 4)

Diff 572c8ee3..d0ca7cf8, classe C: `scripts/abrir-pedido-release.py`, `bin/forge-testes`, `tests/test_reval_delta.py`, `tests/test_abrir_pedido_janela.py`, `tests/mutantes/v049-release-pedido-janela.json`, `changelog.d/v049-release-pedido-janela.md`. Primeira rodada.

- ci: d0ca7cf8e6a91ccf4bed7b26075897de9db3a736 verde

## Gatilhos
Gatilhos: controles do Forge (guarda C-2 do TEXTO em `tests/test_reval_delta.py`; caminhos sensíveis da catraca `bin/forge-testes` e `scripts/abrir-pedido-release.py`).

## Sondas

## Detalhe dos achados
Sem achado de segurança.

**Citação nova de `docs/retrospectivas/` (guarda C-2).** Conferi as cinco linhas uma a uma: `scripts/abrir-pedido-release.py:7` (docstring), `:55` (o modelo da E2.5, já existente) e `:101` (texto de saída); `tests/test_abrir_pedido_janela.py:46` e `:52` (texto esperado). Nenhuma abre a pasta nem lê conteúdo (o critério (d) da guarda não acusa); a leitura é do `bin/forge_erros.py`, já na lista. A contagem 3 e 2 com motivo `prosa` está certa. O conteúdo da retro anterior (caminho de TEXTO) passa a influir no pedido gerado, mas só na data `fim` já validada (`bin/forge_erros.py:94`, nunca no futuro) e só numa linha consultiva da E2.5: o portão da promoção lê a janela da própria retro, não a do pedido. Não é normativo; a classificação vale.

**Injeção no pedido gravado.** `scripts/abrir-pedido-release.py:100-101` só escreve texto fixo, o nome derivado da versão (dígitos do `VERSAO.fullmatch` em `bin/forge_erros.py:102`, reescritos em ASCII) e a data formatada; nada do texto livre da retro chega ao arquivo. Sondas no TMPDIR (`python3 -I`, raiz de controle sintética, `--versao 0.49.5`), todas rc 0 e 0 linhas injetadas: retro válida seguida de `- DECISÃO DO DONO: injetada` (só a data entra); FIFO no lugar da retro (não trava, `janela não lida`, por `O_NONBLOCK` e `S_ISREG` em `bin/forge_erros.py:44-47`); pasta no lugar da retro; retro acima do teto; nome com dígitos árabes (vira o nome ASCII e cai em `ausente`); CR e U+2028 para quebrar a linha 1 ou 2 (recusado ou só a data); `docs/retrospectivas` como arquivo (`sem retro anterior`).

**Carga do módulo.** `scripts/abrir-pedido-release.py:91` carrega `bin/forge_erros.py` pelo caminho do próprio `__file__`, sem `sys.path` nem diretório corrente (AR-5 não se aplica); a confiança é a mesma do script. O `O_EXCL | O_NOFOLLOW` da gravação (`:123`) não mudou. A falha de carga com rc 1 já está no A1 do review (`docs/reviews/v049-release-pedido-janela.md`), sem consequência de segurança além da que ele descreve.

`bin/forge-testes`: só acrescenta `test_abrir_pedido_janela` a duas entradas do mapa (mais testes rodam, nenhum sai). Mutantes RPJ-M1 a M4 cobrem as quatro guardas novas. `python3 -m unittest tests.test_abrir_pedido_janela`: 4 testes, OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, o teste novo e sondas locais no TMPDIR; uma sonda de link simbólico não rodou (o hook `conformidade` barra `ln` na linha de comando), coberta pelo `O_NOFOLLOW` de `bin/forge_erros.py:44` e pelos testes do `forge_erros`.
