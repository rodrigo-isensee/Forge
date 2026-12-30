---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-commit-sumido-diz-o-comando
commit: bc6a2b0877c9d4dc993563ef35d72d86672723ad
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052 (E900.1116, PR 2007)

A mensagem do commit que o git não lê passa a trazer o comando com o sha do próprio commit. Só o texto muda.

- ci: bc6a2b0877c9d4dc993563ef35d72d86672723ad verde

afrouxamento real: não. A única linha de código alterada é o texto devolvido por `motivo_do_ilegivel` (`bin/forge-check:3179`). Nenhuma recusa, condição ou código de saída mudou, e as asserções dos testes antigos só acompanham o texto novo.

## Gatilhos
Gatilhos: controles do Forge (`bin/forge-check`, protegido da catraca).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido:

- **O sha do comando.** Ele vem de `PARECER_CONFERIDO` (`bin/forge-check:2808`), que captura exatamente 40 dígitos hexadecimais minúsculos, com fim de palavra. Os dois chamadores (`bin/forge-check:2445` e `bin/forge-check:3202`) recebem o valor dessa leitura única, `conferidos_do_historico`. O resto da linha do pedido não chega à mensagem.
- **Sonda com 20 entradas** em repositório descartável: separador de comando, substituição, opção antes do sha, tamanho errado, maiúscula, dígito de outro alfabeto, caractere de controle, refspec e nome de ref. Em todas, ou a linha não foi lida como parecer conferido, ou o comando saiu só com os 40 dígitos.
- **As recusas.** O ponto que reprova (`bin/forge-check:2442`) não mudou: a branch de trabalho segue reprovada e o `--previo` segue só avisando, como antes. Nenhum hook nem script do repositório interpreta o texto da mensagem.
- **O efeito do comando.** Ele busca um objeto do `origin` já configurado, sem criar branch nem executar conteúdo. Tornar o commit legível não o aprova: o `pr` ainda exige que ele seja ancestral do head e que o blob do parecer seja o mesmo (`bin/forge-check:2458` a `bin/forge-check:2461`).
- **Teste.** `tests/test_commit_sumido_diz_o_comando.py` rodado à mão: 1 teste, verde. A suíte e a mutação são as do CI do head.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do diff e sonda local; nenhuma varredura adicional foi rodada.
