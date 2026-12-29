---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-simplifica-ci-aviso-root
commit: df3ea9f577aadaab383b0a0d3474388a841000c7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v052, aviso da rodada local como root (E900.608, PR 1929)

- ci: df3ea9f577aadaab383b0a0d3474388a841000c7 verde

## Gatilhos
Gatilhos: nenhum

## Achados

## Sondas

## Parecer
Aprovado, sem achado.

afrouxamento real: não. O diff só acrescenta uma linha de aviso; nenhuma guarda, recusa, seleção de teste ou código de saída muda.

**O aviso muda decisão, código de saída ou o que é gravado?** Não. `avisar_root` (`bin/forge-testes:1702`) não devolve valor, não grava arquivo e só escreve no stderr. É chamada depois do plano pronto e do `--listar` (`bin/forge-testes:1893`), e o registro da rodada não a lê. Teste: `test_o_plano_e_o_codigo_de_saida_sao_os_mesmos`, no verde e no vermelho.

**A variável de ambiente do CI cala só o aviso?** Sim. `SINAIS_DE_CI` só é lida nessa função dentro de `bin/forge-testes`; quem define `CI` à mão perde o aviso e nada mais. Teste: `test_no_ci_nao_avisa`, com os dois sinais.

**Quem lê a saída da ferramenta?** O pre-push e a ferramenta de mutação leem o plano pelo `--listar`, que não avisa. A conferência de reversão usa, na rodada, só o código de saída. O `pronto` junta stdout e stderr, mas decide pelo código e só mostra o texto.

**Dado exposto:** o texto é fixo, sem caminho, nome de usuário nem valor de variável.

**Testes rodados aqui:** `tests.test_forge_testes_aviso_root`, 6 testes, OK. Suíte e mutação são as do CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código e teste do diff; sem ferramenta faltando.
