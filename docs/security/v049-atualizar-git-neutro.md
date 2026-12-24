---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-git-neutro
commit: fdac7917aed45387d55d1a25d7abb6935d79d00b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1724, uma leitura só confere mudanças não salvas)

Revalidação no head fdac7917 (E1.3897), delta `93bf72a2e..fdac7917a`. Os três achados da rodada anterior estão fechados no código e nos testes, sem isenção nova.

**afrouxamento real: não.** A única mudança de código torna a conferência do `forge-upgrade` mais exigente; nenhuma guarda saiu e a lista de isenções de mutante é a mesma, com os três motivos já conferidos.

Gatilhos: execução de processo sobre configuração do projeto, especificação de mutante.

## Delta lido
- Código: uma linha, `bin/forge-upgrade:36`. `bin/forge_versoes.py` e `bin/forge-atualizar` seguem iguais ao que foi revisado.
- Testes e specs: um caso corrigido, dois novos, um mutante novo, um com o teste declarado trocado e um com o trecho acompanhando a linha nova.

## Achados anteriores
- **A1, fechado:** `tests/test_atualizar_git_neutro.py:172` repõe as três configs a cada volta, e o filtro fica num lugar só. O mutante de `bin/forge_versoes.py:516` morreu no CI.
- **A2, fechado:** `test_gancho_de_nome_fora_do_utf8_vai_vazio` confere o evento de gancho com esse nome no comando montado. O mutante de `bin/forge_versoes.py:511` morreu no CI, agora por esse teste.
- **A3, fechado:** `bin/forge-upgrade:36` passa o `-unormal`, como `bin/forge-atualizar:64`; o arquivo não versionado segue fora da conferência do que está no índice. Teste e mutante novos, morto no CI. O texto do changelog agora é fiel.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito.
- ci: run 51593965497 no head fdac7917: concluído com sucesso, com a suíte e as seis specs de mutação do diff em `pass`.
- Rodados aqui: `tests.test_atualizar_git_neutro` e `tests.test_atualizar_tropecos.NaoSalvas` (29 testes, OK).
- Ferramentas: leitura do diff e do log do CI; nenhuma varredura externa.
