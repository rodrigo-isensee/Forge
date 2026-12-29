---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-atalho-aviso-laco
commit: 9f868e2b51114af3a0179e841c71f31234e90b58
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: aviso da limpeza periódica na abertura (PR 1936, E900.649)

Aprovado, sem achado. O PR acrescenta um aviso na abertura do atalho; nenhum controle muda.

- ci: 9f868e2b51114af3a0179e841c71f31234e90b58 verde
- afrouxamento real: não. O diff só acrescenta uma condição que imprime um texto e liga a pausa de leitura; nenhuma recusa, trava, asserção ou mutante saiu, e o atalho não está em `PROTEGIDOS` (`tests/catraca.py:48`).

## Gatilhos
Gatilhos: nenhum

## O que foi conferido
- **Não imprime valor nem dado da máquina:** o texto de `scripts/jarvis-forge:474` é fixo, sem expansão de variável nem de comando. A condição (`scripts/jarvis-forge:472`) testa só a presença da variável; o valor dela não vai para a tela nem para arquivo.
- **Não muda o que a limpeza apaga:** o bloco não altera `limpeza`, o intervalo, o teto nem a chamada da `forge-copia`. O laço começa antes dele (`scripts/jarvis-forge:465`) e segue igual; a recusa da ferramenta (`bin/forge-copia:1896`) não foi tocada. O teste novo confere que as chamadas da limpeza ao fechar e o código de saída são os esperados com a variável presente.
- **O aviso não orienta a contornar o controle:** ele manda abrir a sessão num terminal fora do sandbox, e não retirar a variável.
- **Token do gh:** o aviso sai antes da leitura do token (`scripts/jarvis-forge:481`). A variável `avisou_token`, reaproveitada, só decide a pausa de 3 s (`scripts/jarvis-forge:502`); não influi em ler, validar ou entregar o token.
- **Condição do aviso igual à da recusa:** as duas olham a presença da variável, mesmo vazia. No tmux, vale o ambiente da sessão, que é o que o laço herda.
- **Testes:** usam HOME e comandos falsos em pasta temporária, e passam a retirar a variável herdada do ambiente. O arquivo `tests/test_jarvis_forge_limpeza.py` rodou nesta revisão: 28 testes, todos verdes. As guardas declaradas em `tests/mutantes/v052-atalho-aviso-laco.json` rodaram no CI do head, verde.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Leitura do diff e do atalho e o analisador estático do shell, sem apontamento. O varredor de segredos não está instalado nesta máquina; o diff foi lido por inteiro e não traz segredo.
