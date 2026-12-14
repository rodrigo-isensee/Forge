---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-erros-aviso-bytes-reais
commit: f7a0c4480c453b534e23ad85300705b478d65ea5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049-erros-aviso-bytes-reais (PR 1470, E1.2079), volta 1

Revalidação por delta sobre o head f7a0c448. A 1.ª rodada (head 858b1d66, aprovado sem achado próprio) fica no git.

- ci: f7a0c4480c453b534e23ad85300705b478d65ea5 verde

## Gatilhos
Gatilhos: controles do Forge (`bin/forge_erros.py`, guarda da retro de erros chamada na promoção).

## Delta lido
`forge-check parecer delta` (858b1d66..f7a0c448): no domínio só `bin/forge_erros.py`; fora dele, testes, mutantes e o fragmento do changelog.

O requisito da 1.ª rodada está cumprido. O `ler()` passa a delegar a `ler_bytes()` (bin/forge_erros.py:49-61), que mantém `O_NOFOLLOW`, `O_NONBLOCK`, o `S_ISREG` pelo `fstat` do descritor e o teto de leitura. Também mantém a semântica do `ler()` para quem o chama: o mesmo texto decodificado, ou `None`. O aviso de tamanho (bin/forge_erros.py:82-83) mede `len(dados)`, os bytes lidos no mesmo descritor; não há mais `stat()` pelo caminho. Com isso some a janela de troca do arquivo entre a leitura e a medida. Somem também o tamanho de alvo de link no stderr e o `FileNotFoundError` depois do `ler()`, que a 1.ª rodada classificou como não exploráveis. O arquivo ilegível continua indo a `motivos` (falha fechada na promoção), sem exceção engolida.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Teste-oráculo (EXT-1) não se aplica (construção já entregue). Rodado: `python3 -m unittest tests.test_forge_erros` (70 testes, OK). A suíte inteira foi verificada pelo CI do f7a0c448 (run 49290252429, success). Varredura de segredos e de dependências não se aplica ao delta (sem dependência nova).
