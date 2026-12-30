---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-corrida-segura
commit: 0588bceeaf5e0747a3c5608ab7e8533e0c32d567
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, sobra de instalação interrompida (E900.916, PR 1980)

Aprovado, sem achado no diff.

- ci: 0588bceeaf5e0747a3c5608ab7e8533e0c32d567 verde
- afrouxamento real: não. A mudança só acrescenta uma conferência antes de remover; nenhuma recusa, regra ou teste que existia saiu.

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer pedido pelo brief, porque o diff muda uma remoção de pasta.

## Achados

## Sondas

## Respostas ao brief
- **A troca da pasta entre a conferência e a remoção alcança algo fora da cópia?** Não. `bin/forge-copia:630` abre a pasta sem seguir link, `bin/forge-copia:632` confere onde ela está de fato e `bin/forge-copia:634` entrega à remoção a pasta já aberta, não o caminho. Os dois pontos que removem a sobra passam por aí: `bin/forge-copia:620` e `bin/forge-copia:643`.
- **Janela que sobra:** entre a conferência do lugar e o fim da remoção, a pasta aberta pode mudar de nome ou de lugar; a remoção segue nela e só tira a sobra que já era dela. Se alguém mover uma pasta de verdade para o nome da sobra nesse intervalo, ela é tratada como sobra. Isso exige já poder mover essa pasta, e quem pode movê-la já pode apagá-la: não há ganho para quem ataca.
- **Só aperta?** Sim. O que não se confere fica onde está, e a cópia instala a própria. O efeito colateral é uma sobra que pode ficar no disco, nunca uma remoção a mais.

## O que foi conferido
- 5 trocas (a pasta, a sobra ou uma subpasta dela viram link; a pasta sai da cópia; pasta de verdade movida para o nome da sobra) em 4 momentos: antes, depois da conferência do lugar, no início e no meio da remoção. Nas 16 combinações das quatro primeiras trocas, o conteúdo de fora ficou intacto; as 4 da última são a janela descrita acima.
- O caminho comparado já vem resolvido (`bin/forge-copia:435`), então a pasta de trabalho alcançada por link não gera recusa falsa: a cópia desta revisão está nessa situação e os testes passaram.
- Sem a leitura do lugar pelo sistema, nada se remove: a falha é fechada.
- `tests/test_forge_copia_sobra.py`: 8 testes verdes aqui, com nomes de pasta fora do comum.
- CI do head revisado: suíte, instalação e mutação da spec do diff verdes; falta só a etapa que espera o parecer.

## Limites
- Sondas da função que tira a sobra no início; o outro ponto, o do clone que falha, foi lido no código e é coberto por teste e mutante próprios.
- Medido num sistema só.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, sondas em pasta descartável e o CI; nenhuma varredura adicional foi rodada.
