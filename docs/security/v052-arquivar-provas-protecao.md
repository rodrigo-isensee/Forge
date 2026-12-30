---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-protecao
commit: ed7a5c10146b5ee7b5d2daa72f5aefa6b4ab5f9b
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, guarda da parte arquivada (E900.1277, PR 2025)

**Veredito:** reprovado por um bloqueante, com correção de uma linha. O resto da guarda faz o que o PR promete, na parte e no pedido.

- afrouxamento real: não. Contra a `develop`, a guarda só soma casos; em 6 mil edições sorteadas, nenhuma recusa da base sumiu.

Gatilhos: controles do Forge (hook `conformidade`, caminho protegido pela catraca).

- ci: ed7a5c10146b5ee7b5d2daa72f5aefa6b4ab5f9b verde

## Achados
- A1 (bloqueante) hooks/conformidade.py:1848 · reproduzido: a conta das linhas de portão só trata LF e CR como quebra, e os leitores que decidem (selo no disparo, entrega conferida no portão) usam a quebra larga da biblioteca padrão. Nos outros 8 separadores, a linha nova passa pela guarda e conta como prova.

## Sondas
- S1 · Edit no pedido que põe uma linha de selo depois de um separador que não é LF nem CR (8 separadores) · espera: recusa, código 2 · obtido: aceita, código 0, e o leitor do selo conta a linha
- S2 · Write no pedido que põe uma linha de entrega conferida depois de um separador que não é LF nem CR (8 separadores) · espera: recusa, código 2 · obtido: aceita, código 0, e o leitor do portão conta a linha

## Detalhe dos achados
- **A1, severidade alta, esforço P, dono: o autor do PR.**
  - **Quem decide:** `secoes_por` (`bin/forge-check:9462`) alimenta o leitor do selo (`bin/forge-check:12943`) e o da entrega conferida (`bin/forge-check:2092`); o hook `agentes` conta a entrega do mesmo modo (`hooks/agentes.py:988`). Não é só métrica: o placar e a governança são os casos menores.
  - **Quem alcança:** uma sessão com escrita no pedido, a mesma ameaça que esta guarda existe para barrar.
  - **Já existia antes deste PR:** sim, na base o resultado é igual, e lá o CR também passava. Bloqueia aqui porque o PR tem por objetivo ver a linha escondida por quebra solta e diz ler a quebra como os leitores, o que só vale para o CR.
  - **Correção mínima:** na linha 1848, trocar a normalização do CR pela junção com LF das linhas de `texto.splitlines()`, a mesma quebra dos leitores. Ajustar a docstring e a frase do CR em `docs/hooks.md:67`, e pôr no teste do CR um caso por separador.
  - **Correção conferida numa cópia:** os 10 separadores passam a recusar no Write e no Edit, e `tests/test_partes_protegidas.py` segue verde. Em 6 mil edições sorteadas, as que dão linha nova ao leitor e passam pela guarda caem de 111 para zero. Somem 20 recusas do head, e em nenhuma o leitor ganha linha.
  - **Decisão do dono e referência:** não têm o problema. A decisão já é lida com a quebra larga, e o leitor da referência só separa por LF e CR.

## O que foi conferido
- **Trocar, repetir, mover e apagar:** trocar uma linha guardada por outra, repetir, mover entre pedido e parte e apagar para pôr de volta em duas escritas são recusados, com Write, Edit e MultiEdit. Esconder uma linha que já existe também.
- **Caminhos:** pasta acima, barra dupla, link de arquivo e de pasta, parte sem pedido e nome quase igual são recusados. Outra caixa na pasta, outra extensão e subpasta ficam livres, e o leitor não as abre.
- **Bash:** 17 formas de escrita e remoção na parte são recusadas; a remoção por curinga fica livre, igual no pedido, e a parte que falta faz o leitor recusar o pedido.
- **Parte e referência:** o sha256 da referência prende o conteúdo da parte; a parte mudada torna o pedido ilegível, nunca "sem prova".

## CI e testes
No head revisado, a suíte, a instalação, a mutação do diff e a catraca terminaram verdes; pendente só `bateria (espera parecer)`. Aqui rodaram `tests/test_partes_protegidas.py` (10 testes, verdes) e as sondas próprias, em pasta descartável.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais; não rodei varredura de segredo nem de análise estática nesta revisão.
