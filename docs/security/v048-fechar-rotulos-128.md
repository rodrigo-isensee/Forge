---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-rotulos-128
commit: e7948ecb9f25edb9afd25f75b443141a1829e01d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048-fechar-rotulos-128 (PR #1037, E14.569, 1ª rodada)

- ci: e7948ecb9f25edb9afd25f75b443141a1829e01d verde

## Gatilhos
Gatilhos: controle do fluxo de release (bin/forge-fechar, PR da main), rótulo afrouxa-regra.

## Achados

## Sondas

## Detalhe dos achados
Escopo lido: o diff `e79af449...e7948ecb` inteiro (bin/forge-fechar, tests/test_fechar_corte.py, os dois arquivos de mutantes, o fragmento do changelog).

Objetivo de segurança do brief, conferido:
- Nenhum item rotulado some por falha de leitura do git: `na_versao` (bin/forge-fechar:1670) só devolve 1 (fora da versão) para o código 1 do merge-base na homolog ou o 0 na main; qualquer outro código, nas duas leituras, devolve 2, e `itens_com_rotulo` (bin/forge-fechar:1686-1687) põe o item no "não li". O oid vazio (linha sem merge commit) e o objeto ausente saem com 128 e caem no "não li" (teste da linha 500, itens #914 e #915). A linha vazia da lista (lista do gh vazia) é pulada em bin/forge-fechar:1685, sem gerar "não li #".
- A saída não mistura texto do git no corpo: as duas chamadas ao merge-base mandam o stderr a /dev/null e o corpo (bin/forge-fechar:1725, `$(itens_com_rotulo ...)`) captura só o stdout; o aviso vai ao stderr (linha 1690). No corpo entram só o número do PR (campo numérico do gh) e texto fixo.
- Entrada: o oid vem do campo mergeCommit da API do gh, com aspas em `"$1"`; sem caminho realista de injeção de opção (um sha que começasse por `-` exigiria controle da API). Sem achado.
- set -e e códigos: `na_versao "$oid" || r=$?` e os `|| rc=$?` não abortam o script; o `rc` da 2ª leitura só é sobrescrito quando ela falha, e chega a ela só com o 0 da 1ª.

Testes: test_pr_da_main_cita_os_itens_com_afrouxa_regra corrige o valor esperado que afirmava o defeito (itens #914 e #915 antes sumiam); test_merge_base_da_main_fora_de_0_e_1_cai_no_nao_li cobre 0, 1, 2 e 128 na main. Mutantes M1 a M7 do arquivo novo e M1 a M5 do arquivo realinhado morrem (rodados aqui).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: forge-mutante, o linter de shell (sem aviso no nível warning), os dois testes do pedido rodados localmente (OK), CI do head conferido. Faltou no ambiente: gitleaks (lacuna; o diff não traz credencial nem configuração).
