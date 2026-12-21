---
tipo: review
contrato: 1
pedido: release-0.50.4
branch: melhoria/v050-retro-le-pedido-grande
commit: 6ce873bc39f62d35e8cab43bc9b4804f193b3ef2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: release-0.50.4 (E3.5, PR 1634, teto de 2 MB do registro do pedido)

Escopo lido: `git diff e21105d0..6ce873bc` (1 commit, 8 arquivos, 19 linhas em `bin/forge_erros.py`, dentro do teto H1). Decisão que cobre o afrouxamento: DECISÃO DO DONO 21/12 08:36 (O1), no `## Decisões` do pedido; cartão ARQUIVAR-REGISTRO-PEDIDO-GRANDE no `KANBAN.md`.

## Achados
- A1 (recomendado) tests/test_forge_erros.py:314 · A docstring diz "no prazo, é lido e avisa", mas o teste prova o contrário: 1.020.000 bytes ficam abaixo dos 90% de 2 MB e a asserção exige stderr vazio. Trocar por "é lido sem aviso".
- A2 (recomendado) tests/test_forge_erros.py:203 · Duas linhas em branco entre o setUp e o tamanho dentro da classe AvisoDeTamanho; uma basta, como no resto do arquivo.

## Sondas

## Parecer
Aprovado. O que o brief pede, conferido na leitura:
- `teto_do_pedido()` (`bin/forge_erros.py:66-68`) devolve 2_000_000 até 2027-01-10 inclusive e 1_000_000 depois, pelo relógio `agora` do módulo; a data e o teto são constantes no código, sem variável de ambiente nem argumento que adie. `erros_dos_pedidos` lê o teto uma vez por chamada e o aviso de 90% segue o teto do dia.
- O teto da retro (`TETO`, `bin/forge_erros.py:113`) e o `TETO_DO_HISTORICO` ficam intactos; o teste `test_teto_da_retro_nao_muda` prova a retro em 1 MB dentro do prazo. O `arquivar-historico` do `forge-check` segue no `TETO` de 1 MB para o arquivo novo, o que é o certo: o arquivado continua legível depois de 11/01.
- As 4 specs antigas (`v048-forge-erros`, `v049-erros-aviso-bytes-reais`, `v049-erros-aviso-tamanho`, `v051`) mudam só o `de`/`para`, para o texto novo das mesmas linhas, sem trocar guarda nem testes.
- Guardas mudadas com mutante declarado em `tests/mutantes/v050-retro-le-pedido-grande.json`: a data do vencimento, o valor do teto, a comparação invertida, o limite inclusivo e a leitura com o teto do dia; cada uma tem teste de comportamento do ramo (a data 11/01 0:00 recusa o v049 de 1,02 MB).
- Testes determinísticos: a `Base` fixa o relógio em 2027-01-01 e o restaura no `tearDown`; o `AvisoDeTamanho` fixa 11/01 e segue provando o regime de 1 MB.
- Título com `[afrouxa-regra: R-CONFORMIDADE O1 2 MB até 10/01]`, como a E3.4 prescreveu; o motivo (DECISÃO DO DONO 21/12 08:36) e o critério de reversão (vence sozinho em 11/01; limpeza da constante depois) estão no corpo do PR. Fragmento `changelog.d/v050-retro-le-pedido-grande.md` presente.

Nota fora do código, sem achado: o corpo do PR deixou a linha "Rótulo:" com o texto do modelo; vale preenchê-la com a linha DECISÃO DO DONO 21/12 08:36 antes de o dono aplicar o rótulo.

Verificado à mão: `python3 -m unittest tests.test_forge_erros` com 75 testes OK. A mutação local não rodou (o `forge-mutante` recusou pela carga da máquina, load1/nproc 1.00 no teto 0.75); vale a do CI no mesmo head, `mutação (specs do diff)` verde para as 5 specs do diff. A suíte inteira, pelo CI.

Os dois achados são recomendados e não devolvem: são texto de teste, sem efeito no comportamento.

- ci: 6ce873bc39f62d35e8cab43bc9b4804f193b3ef2 verde
run 50794495479 no head: suíte 10/10, instalação, mutação das 5 specs do diff, catraca (conferência) e passos verdes; pendente só `bateria (espera parecer)`.
