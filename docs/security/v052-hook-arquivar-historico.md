---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-hook-arquivar-historico
commit: 26d868bc1d62a9c2e5e48557bdbb59840d320fed
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.911 (PR 1979)

Aprovado, sem achados. O arquivamento do histórico passa pela mesma política de caminhos das outras gravações no pedido: os outros papéis são recusados e o Jarvis segue podendo arquivar.

Gatilhos: controles do Forge (`hooks/conformidade.py`).

- ci: 26d868bc1d62a9c2e5e48557bdbb59840d320fed verde

## Achados

## Sondas

## Respostas às perguntas
1. **A mudança só aperta?** Sim. O código ganha uma entrada na lista do que a ferramenta grava (`hooks/conformidade.py:1376`), com destino em `docs/pedidos`. A entrada só leva a uma conferência de caminho a mais (`hooks/conformidade.py:3433-3453`); nenhuma condição, recusa ou papel saiu.
2. **O destino declarado cobre o que o subcomando grava?** Sim. Ele regrava o pedido e cria o arquivo em `docs/pedidos/arquivo/`, abaixo da mesma pasta protegida (`bin/forge-check:10358-10418`).
3. **A ajuda recusada aos outros papéis é igual à dos outros subcomandos?** Sim, igual à do `anotar` e à do `pedido`, que têm o mesmo destino, com a mesma mensagem. Para o Jarvis, a ajuda segue livre.
4. **O papel só de leitura muda?** Não. Ele já era recusado antes, pela lista própria dele.
5. **Algum caso piorou?** Não. O modo de reconhecer o comando não foi tocado, e nenhum comando recusado na develop passou a ser aceito.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma recusa saiu, nenhum papel ganhou permissão e nenhum teste existente foi alterado. O único efeito é recusar a outros papéis uma gravação que antes passava.

## Provas
- Comparação do hook da base com o do PR em 25 comandos e 3 papéis (desenvolvimento, só leitura e Jarvis), 75 casos: 9 diferenças, todas de aceito para recusado, todas do papel de desenvolvimento com o `arquivar-historico`. Os casos do Jarvis e os de leitura ficaram iguais.
- `tests.test_hook_arquivar_historico`: 4 testes, `OK`, na cópia de revisão.
- Suíte e mutação da spec do diff (`tests/mutantes/v052-hook-arquivar-historico.json`): verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a comparação acima e o teste do diff. Suíte e mutação só no CI.
