---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-quadro-modulo-linha
commit: 7aad1a8ac3e755127585e0f3cd1795eda0b712d9
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, a `linha_movida` do quadro em módulo próprio (E900.1892, PR 2111)

**Veredito:** aprovado, com duas recomendações não exploráveis (A1 e A2).

Gatilhos: controles do Forge (`bin/forge-check` e `bin/forge_check_quadro.py`, caminhos protegidos pela catraca).

- ci: 7aad1a8ac3e755127585e0f3cd1795eda0b712d9 verde

afrouxamento real: não. A árvore sintática das duas funções movidas é igual à da base, descontados o parâmetro `fc` e o prefixo `fc.`. Nenhuma recusa, ordem, texto ou asserção saiu, e o módulo segue sob o prefixo protegido.

## Achados
- A1 (recomendado) bin/forge-check:7200 · não explorável: só com a cópia misturada. Reproduzido: `forge-check` deste head com o módulo da base grava a linha no histórico e sai com 1, sem mover o quadro, porque a `linha_movida` só é buscada depois da gravação.
- A2 (recomendado) bin/forge-check:14198 · não explorável: nada é gravado. Reproduzido: módulo presente com bytes inválidos, sintaxe quebrada ou vazio dá saída 1 e o erro cru no `movimento` e no `ao_anotar`, não 2 e a mensagem. É anterior a este PR.

## Detalhe dos achados
- **A1, severidade informativa, esforço P, dono: `tech-lead`.** Antes, a função estava no próprio `forge-check` e não podia faltar. Agora, um módulo de outra versão tem o `cmd_movimento` e não tem a `linha_movida`. O git troca os dois arquivos juntos, então o caso pede cópia alterada à mão ou atualização interrompida, e quem altera a cópia já grava no quadro. O quadro fica intacto e o `kanban --gerar` o refaz do histórico. Correção mínima: conferir, antes da primeira gravação, que o módulo tem as duas funções, com a saída 2.
- **A2, severidade informativa, esforço P, dono: `tech-lead`.** É o A1 do parecer do PR 2108 (`docs/security/v052-quadro-modulo-movimento.md`), ainda aberto; este PR não toca o `modulo_do_bin`. O alcance cresce para o `ao_anotar`. Correção mínima: a mesma daquele parecer, em item próprio.

## O que foi conferido
- **Mesmo comportamento:** 13.440 chamadas diretas da `linha_movida` na base e no head (seções repetidas, ausentes, sem tabela, com CR, cartão repetido, destino desconhecido, `topo` dentro e fora da tabela) deram resultados idênticos.
- **`movimento`, módulo ausente, pasta no lugar ou link quebrado:** saída 2, quadro igual e histórico não criado. O módulo é carregado antes de qualquer gravação (`bin/forge-check:7195`).
- **`ao_anotar` (`bin/forge_erros.py:268`), nos mesmos casos:** saída 2, quadro igual e histórico não criado; a chamada vem antes da troca do quadro. Só o arquivo da trava é criado, e ela é solta na saída. Hoje só os testes chamam essa função.
- **Módulo ilegível (bytes inválidos, sintaxe quebrada, vazio):** saída 1 nos dois, também sem gravar (A2).
- **Comando `anotar`:** não depende do módulo; gravou a linha normalmente com ele ausente ou estragado.
- **Trava, leitura sem seguir link e troca por temporário:** `mover_no_quadro` e `ao_anotar` não mudaram.
- **Catraca e selo:** `bin/forge_check_` em `PROTEGIDOS` (`tests/catraca.py:51`) e no `escritor_do_resultado` (`bin/forge-check:2334`) cobrem o módulo.
- **Mutantes:** nas specs antigas só mudam o arquivo apontado e o prefixo `fc.`; as seis specs do diff estão verdes no CI.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a conferência da catraca e a mutação do diff estão verdes; pendem só os pareceres e o rótulo. Aqui rodaram `tests/test_sobreposicao_quadro.py` e `tests/test_forge_erros.py` (178 testes, verdes) e as sondas, em pasta descartável. Não rodaram aqui a suíte completa nem a mutação.

Não provado: o módulo sem permissão de leitura. O usuário das sondas lê o arquivo mesmo assim, e o comando funcionou.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão por leitura do diff, comparação da árvore sintática e sondas locais; nenhuma ferramenta de varredura foi usada.
