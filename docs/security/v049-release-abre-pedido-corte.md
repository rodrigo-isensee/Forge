---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-release-abre-pedido-corte
commit: d56552fbb000b8a587d23458f07a7891b743de89
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (E1.1164, PR 1360, RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA fatia 2)

Primeira rodada sobre o diff 572c8ee3..d56552fb (bin/forge-fechar, tests/test_fechar_corte_pedido.py, tests/mutantes/v049-release-abre-pedido-corte.json, changelog.d). Classe C (sensível da catraca: bin/forge-fechar). Cópia própria por `forge-copia clone`.

- ci: d56552fbb000b8a587d23458f07a7891b743de89 verde (check-runs do commit: as 10 partes da suíte, instalação, teto de pulados, bateria (passos, pareceres, verificações longas, python 3.14), catraca e conferência, todos success; só `bateria (espera parecer)` pendente, que espera os pareceres)

Gatilhos: script de controle da fábrica (bin/forge-fechar) que grava arquivo derivado de entrada (versão do contador e pasta do --quadro)

## Conferido
- Execução do script: `python3 -I` (bin/forge-fechar:2040), sem o caminho do script da pasta corrente (AR-5); o caminho do script vem do `$eu` resolvido por `pwd -P` (bin/forge-fechar:332), irmão do bin/ da própria fábrica, não da cópia de trabalho nem do PATH.
- Entrada: a versão é a do contador da origin/develop casada por `^[0-9]+\.[0-9]+\.[0-9]+:` (bin/forge-fechar:2087) e o script a revalida em ASCII estrito antes de compor o nome (scripts/abrir-pedido-release.py, PARTE e VERSAO; A1 do parecer v049-release-abre-pedido); a pasta é `$quadro/docs/pedidos`, do operador (`--quadro`, padrão ~/.forge-contrib), sempre entre aspas; sem travessia nem injeção de argumento.
- Escrita: o script grava com O_CREAT|O_EXCL|O_NOFOLLOW e recusa pasta link; pedido existente fica igual (rc 1) e a falha não para nem desfaz a marca (rc 0, só aviso no stderr), provado por test_pedido_ja_existente_fica_igual, test_script_que_falha_so_avisa e test_script_ausente_so_avisa.
- --dry-run não roda o script (test_dry_run_so_diz_que_rodaria); ramo da marca com leitura em erro não abre pedido (`$r != erro`, bin/forge-fechar:2096).
- O passo só grava arquivo local: não commita, não envia, não chama o gh; não toca regra, hook, workflow nem tests/config.json, logo não afrouxa regra.
- Teste do item rodado neste head: `python3 -m unittest tests.test_fechar_corte_pedido`, 6 OK. Os mutantes de tests/mutantes/v049-release-abre-pedido-corte.json cobrem as seis linhas de guarda novas.

## Parecer
Aprovado, sem achados. A linha de aviso sugere `python3 $abre ...` sem `-I` e sem aspas; é texto para o operador copiar, não caminho que decide, sem caminho de ataque.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e teste local; varredura de segredos e de dependências não se aplica ao delta (sem segredo nem dependência nova).
