---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-binario-plugin
commit: 41437597f5597b99fff9c1b0b183a8be1e6051ee
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3098, PR 1620, HOOK-PARECER-SEM-BINARIO-DO-PLUGIN), revalidação da volta E1.3110

## Parecer
Aprovado no head 41437597. Revalidação pelo delta: `forge-check parecer delta` sobre 5e6b8797..41437597 listou no domínio `changelog.d/v049-parecer-binario-plugin.md`, `hooks/parecer.py`, `tests/apoio_volta_unica.py`, `tests/mutantes/v049-parecer-binario-plugin.json`, `tests/mutantes/v049-parecer-binario-plugin-2.json`, `tests/provas/v0479-corpus-custo.md`, `tests/test_hook_parecer_binario.py`, `tests/test_pr_hook_prazo.py` e `tests/test_pr_hook_rapido.py`; li só o diff 39fc7d2c..41437597 (os commits entre 5e6b8797 e 39fc7d2c são os pareceres). A 1.ª rodada (head 5e6b8797) segue valendo para o resto.

A1 da 1.ª rodada e A1 da segurança: atendidos. Em `hooks/parecer.py:922-928`, com o motivo do prazo e um pedido só na branch, o contorno sai com o pedido real por `shlex.quote`; com dois ou mais, o marcador `PEDIDO`; sem a base local, `BASE`. Os marcadores sem `<>` não viram redirecionamento quando colados no shell, e o teste `test_comando_colado_numa_pasta_com_arquivo_pedido_nao_redireciona` prova isso rodando o comando por `bash -c` numa pasta com arquivo `pedido`, com ambiente limpo. A guarda nova `if motivo and len(pedidos) == 1` (`hooks/parecer.py:926`) tem um mutante por condição em `tests/mutantes/v049-parecer-binario-plugin-2.json` (`>= 1`, `False` e sem o `motivo`), cada um com teste de comportamento do ramo; o `de` da guarda da base ausente em `tests/mutantes/v049-parecer-binario-plugin.json` foi realinhado para `"BASE"` e barra a mesma guarda. Os jobs de mutação das duas specs estão verdes no CI do head.

Esperados trocados depois da versão aprovada (a catraca aponta): `tests/test_pr_hook_prazo.py:218` e `tests/test_pr_hook_rapido.py:96` trocam `pr <pedido> --ref` por `pr p1 --ref`. O esperado novo é o comportamento novo (o pedido único do cenário, citado) e tem o mesmo rigor: binário do plugin, branch, base e o início da citação seguem exigidos, e o texto antigo falharia com o código novo. Não há afrouxamento de teste nem afrouxamento real: a recusa continua com saída 2, a mesma regra e o mesmo motivo; só a cauda do contorno muda. O rótulo `afrouxa-regra` que a catraca pede por `hooks/parecer.py` e `hooks/_comum.py` é do dono; é falso positivo de controle tocado.

Corpus: conferi a conta. 7182392 + 480 = 7182872; o delta local no 3.14 é 7210761 - 7210281 = 480; subprocessos iguais (6816), 557 execuções. Sobre 7150166, +32706, +0,4574%, dentro da alçada de +0,5% das ordens em vigor do dono; folga restante cerca de 3050 passos. A medida do 3.12 vale pelo CI: a suíte, com ruído zero no corpus, passou nas 10 partes no head. Custo aceitável: a volta só lê o tamanho da lista que o `verificar` já calculava.

Tamanho: o delta de código é de 6 linhas em `hooks/parecer.py`, mesmo comportamento (H1). Legibilidade: o contorno é formatado duas vezes (o marcador e, com um pedido, o real); aceitável, sem achado.

Testes: rodei os 3 módulos que o delta toca, `python3 -m unittest tests.test_hook_parecer_binario tests.test_pr_hook_prazo tests.test_pr_hook_rapido`: 70 testes, OK. A suíte inteira, no CI.

- ci: 41437597f5597b99fff9c1b0b183a8be1e6051ee verde
fora `bateria (pareceres)`, `bateria` e `catraca` (a catraca espera o rótulo do dono); run 50653405858 concluído com sucesso no head.
