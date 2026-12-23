---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-guarda-chuva-fica
commit: 5ba30c337a5b6a465efa9135ead98ab764d3501f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: guarda-chuva fica no fechamento (v049, E1.3577, PR 1696)

## Achados
- A1 (recomendado) bin/forge-fechar:88 · o cabeçalho diz que o --dry-run "decide igual", mas o ensaio só cobre o --cartao: com `Cartão: K-1` só no corpo do PR, o --dry-run não imprime nada sobre K-1 e a execução decide sobre ele. Já era assim antes do PR; dizer "dos --cartao" no comentário ou ensaiar também os do corpo.

## Parecer
Aprovado. O diff faz o que as etapas E1.3531 e E1.3576 pedem: 42 linhas a mais e 9 a menos em `bin/forge-fechar`, um comportamento só.

**Guarda-chuva só pelo começo do título: sim.** Sonda minha com as linhas reais do quadro copiadas para um quadro fictício em pasta temporária, com `gh` e `forge-check` falsos:
- na execução com destino Pronto, os 6 cartões ficam, com um aviso cada e código 0: SIMPLIFICA-BRIEFS, SIMPLIFICA-CI, SIMPLIFICA-FECHAR, SIMPLIFICA-GERADOR-DE-BRIEF, SIMPLIFICA-HOOKS e SIMPLIFICA-MUTANTES;
- na mesma execução, FECHAR-CARTAO-E-ROTULO-ERRADOS, que cita a palavra no meio do título, move;
- com destino "Aguardando sua validação", o `--dry-run` anuncia o movimento de todos, como antes.

**Mesma função no `--dry-run` e na execução: sim.** `mover_cartoes` e `ensaiar_cartoes` decidem por `cartao_parado`, e os dois ensaios (o da branch e o do `--limpar`) passam por `ensaiar_cartoes`. Na sonda, os dois ensaios deram os mesmos 6 que ficam e os mesmos que movem na execução. O limite é o do A1: o ensaio só recebe os `--cartao`.

**Afrouxamento real: não.** O fechamento passa a mover menos cartões; nenhum portão, check, parecer ou código de saída muda, e nenhum teste antigo foi alterado.

Leitura do código:
- a leitura da linha do quadro ficou num lugar só (`linha_do_cartao`), com o filtro de 7 células de antes; o ID é comparado por igualdade;
- o aviso só imprime o ID já validado, sem texto do quadro;
- limite aceito: a marca é o texto literal. Título com a palavra em negrito ou entre crases, ou escrita sem hífen, move como cartão comum (sonda). Nenhum cartão do quadro está escrito assim hoje.

Testes e mutantes: `tests.test_fechar_move_cartao` rodado aqui, 43 testes, OK. No CI, os 14 mutantes das duas specs (`tests/mutantes/v049-fechar-guarda-chuva-fica.json` e `-2.json`) morreram, lido no log dos dois jobs de mutação. A suíte inteira não foi rodada aqui.

- ci: 5ba30c337a5b6a465efa9135ead98ab764d3501f verde

Lido no `gh pr checks 1696`: tudo verde ou pulado por ser job de push; pendente só o status `bateria (espera parecer)`, que espera os pareceres.
