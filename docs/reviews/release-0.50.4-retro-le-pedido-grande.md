---
tipo: review
contrato: 1
pedido: release-0.50.4
branch: melhoria/v050-retro-le-pedido-grande
commit: cd7d096a1966af3aaa57f17d5de1aeafebc6d4f6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: release-0.50.4 (E3.8, PR 1634, revalidação da volta 1: vencimento em UTC)

Revalidação (H3, `R-REVIEW`): delta lido pelo `forge-check parecer delta`, intervalo `6ce873bc..cd7d096a`, no domínio só `bin/forge_erros.py`, `tests/mutantes/v050-retro-le-pedido-grande.json` e `tests/test_forge_erros.py`; os pareceres de QA e segurança do intervalo ficam fora do domínio. A 1.ª rodada (E3.5, no `6ce873bc`) segue valendo para o resto.

## Sondas

## Parecer
Aprovado. O que o brief pede, conferido no delta:
- `teto_do_pedido()` (`bin/forge_erros.py:72-74`) lê o vencimento por `hoje()` (`bin/forge_erros.py:67-69`), a data em UTC; o fuso do processo não adia o prazo. O comentário da DECISÃO DO DONO (linhas 22-24) diz o relógio em UTC e que nem a variável nem o fuso adiam.
- O `agora` do fim da janela (`bin/forge_erros.py:20`) e os usos dele (linhas 125 e 151) ficam inalterados.
- Testes: a `Base` fixa `fe.hoje` em 2027-01-01 e o restaura no `tearDown` junto do `agora`; o `AvisoDeTamanho` fixa 11/01 pelo `hoje`; o `no_dia` do `TetoAmpliado` passa a fixar o `hoje`. Determinísticos.
- Teste novo `test_o_fuso_do_processo_nao_adia_o_vencimento`: subprocesso com `-I`, ambiente limpo (só `TZ`), fusos `AAA+24:59` e `AAA-24:59`; com o fim ontem dá 1 MB e com o fim hoje dá 2 MB, nos dois sentidos.
- Mutante novo em `tests/mutantes/v050-retro-le-pedido-grande.json` para a guarda do relógio (`bin/forge_erros.py:69`, trocar o relógio UTC pelo local), ligado ao teste novo; os dois mutantes da comparação da data acompanham o texto novo da linha.
- Os recomendados A1 e A2 da 1.ª rodada foram aplicados: a docstring diz "lido sem aviso (abaixo de 90% de 2 MB)" e a linha em branco dupla saiu.

Verificado à mão: `python3 -m unittest tests.test_forge_erros` com 76 testes OK. A mutação local recusou pela carga (load1/nproc 1.00 no teto 0.75); vale a do CI no mesmo head, `mutação (specs do diff)` verde para as 5 specs. Sonda do mutante do relógio numa cópia do módulo fora da árvore: com `TZ=AAA+24:59` o original dá 1 MB/2 MB e o mutante 2 MB/2 MB; com `TZ=AAA-24:59` o original dá 1 MB/2 MB e o mutante 1 MB/1 MB, ou seja, o teste o mata nos dois sentidos. A suíte inteira, pelo CI.

- ci: cd7d096a1966af3aaa57f17d5de1aeafebc6d4f6 verde
run 50805215866 no head (completed success): suíte 10/10, instalação, mutação das 5 specs do diff, catraca (conferência), passos e verificações longas verdes.
