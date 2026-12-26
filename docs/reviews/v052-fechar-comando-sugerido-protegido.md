---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-comando-sugerido-protegido
commit: c53296a45848a91a2a6e6f423559f4faeb40ed88
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, E900.295 (PR 1791)

Aprovado, com dois achados recomendados. O PR faz o que o item pede: os comandos de conferência alterados saem por uma função só, e a decisão de apagar ou manter a cópia não muda.

- ci: c53296a45848a91a2a6e6f423559f4faeb40ed88 verde

## Achados
- A1 (recomendado) bin/forge-fechar:962 · com mudança só dentro de um submódulo, o status sugerido sai limpo (reproduzido em repositório de brinquedo; a forma anterior mostrava ` m sub`), e quem confere não vê por que a cópia ficou; um comentário na linha impressa, como o da marca no índice, resolve
- A2 (recomendado) docs/fechamento-integrador.md:27 · o passo 7 ainda cita a leitura pendente como `git -C <clone> status --short --branch --ignored` e não diz que, com filtro na config da cópia, sai a leitura dos filtros no lugar do status

## Respostas às perguntas
1. **O prefixo único é a forma mais simples, sem repetir proteção que o script já tem?** Sim. O script protege o git que ele mesmo roda pelo ambiente (`git_ambiente`), que não acompanha o texto colado noutro terminal; por isso a linha impressa precisa levar a proteção escrita. `conferencia` concentra o prefixo, que antes não existia em nenhum dos pontos, e `status_sugerido` reaproveita `copia_define`, já existente, em vez de ler a config de outro jeito. São 22 linhas mexidas em `bin/forge-fechar`, dentro do teto por item.
2. **As asserções que mudaram de texto perderam verificação?** Não. As positivas exigem agora o prefixo inteiro, ou o trecho final dele em `tests/test_forge_fechar.py`, mais a pasta e o subcomando de antes. As negativas passaram a procurar `-C <pasta> ...`, trecho que as duas formas contêm; mantidas como estavam, não achariam mais nada. As duas specs de mutante antigas só trocaram o texto procurado e mantêm guarda e teste. É o que explica o aviso "valor esperado trocado" da catraca.
3. **O doc de fechamento precisa acompanhar agora?** Deve acompanhar, mas não segura o merge: o texto segue certo no que importa (sai uma leitura, nunca o comando que apaga), e quem usa copia a linha impressa, não a do doc. Fica no A2, para cartão.

## Afrouxamento
**afrouxamento real: não.** Comparado com a develop, nenhuma recusa, guarda ou teste saiu. O A1 é perda de informação no comando sugerido, não de controle: a cópia com submódulo continua retida.

## Provas
- `tests.test_fechar_limpar_clone.ComandoSugeridoProtegido` e `ComandoSugeridoSemMergeProtegido`: 12 testes, `OK`.
- `tests.test_forge_fechar.LimparClones` e `LimparSemMerge`: 30 testes, `OK`.
- `shellcheck bin/forge-fechar`: sem achado.
- Suíte, instalação, catraca e a mutação das três specs do diff: verdes na rodada terminada do commit revisado. Não refeitas aqui.

## Parecer
Aprovado. A1 e A2 viram cartão e não devolvem a entrega.
