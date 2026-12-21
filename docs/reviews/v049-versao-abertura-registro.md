---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-abertura-registro
commit: 710a2f1e0a0dabf337769772b185364554b8c297
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (PR 1640, registro de abertura no doutor)

## Sondas

## Parecer
Aprovado na revalidação. Delta lido: `forge-check parecer delta docs/reviews/v049-versao-abertura-registro.md`, intervalo 68b51bd8d7e3c521269dfb37094b94ec6b7f7cc4..710a2f1e0a0dabf337769772b185364554b8c297, no domínio `hooks/doutor.py`, `tests/test_doutor.py` e as três specs de `tests/mutantes/v049-versao-abertura-registro*.json`. Só esse delta foi relido; o resto vale pelo parecer anterior (no 68b51bd8d).

- A1 da segurança (trava que não abre): `gravar_abertura` agora envolve `hook.trava()` num `try/except OSError` externo, e as duas falhas (ao gravar e ao abrir a trava) passam por `descartar_abertura`, que registra no `erros.log` e apaga o registro velho sem deixar a falha do unlink subir (V1.2e-b). Função pequena, sem duplicação. O teste novo pelo principal (`.trava` virou pasta) confere rc 0, registro apagado e `IsADirectoryError` no log; a guarda externa tem mutante próprio em `tests/mutantes/v049-versao-abertura-registro-3.json`, morto. Efeito lateral aceito: se só a liberação da trava falhasse depois de gravar, o registro sairia também; é o lado conservador do V1.2e-b, sem leitor ainda.
- A1 do review anterior (mortes por exceção): resolvido. O caso novo pelo principal no Stop (link, lista e `null` em `abertura`) confere o arquivo intacto e o `erros.log` vazio, e o teste do registro apagado no meio do Stop troca a exceção por `self.fail`. Rodadas por mim no `commit:`, as três specs dão 17 de 17 `morreu`, nenhum `erro`.
- O mutante da trava (V1.2d) acompanha a indentação nova (o `de` casa com o código atual e o mutante morre).
- Testes que o delta toca: `python3 -m unittest tests.test_doutor`, 149 testes, OK. `bin/forge-mutante --cobertura --base 7c1ae84bb`: toda condição nova coberta por mutante declarado.
- Tamanho (H1): o delta soma 30 linhas em `hooks/doutor.py`; o item segue abaixo do teto e num comportamento só.
- Commits do delta contra o Entregar: E1.3211 (fix, teste e mutante), mensagens em Conventional Commits.
- Segurança: parecer próprio da `security-engineer`, revalidado no 8fbcd0247, citado sem refazer.

- ci: 710a2f1e0a0dabf337769772b185364554b8c297 verde
runs 50892501238 (CI), 50892501282 (Catraca) e 50892501236 (Obsoletas) concluídos com sucesso no `commit:`; o descendente 8fbcd0247 só traz o parecer de segurança.
