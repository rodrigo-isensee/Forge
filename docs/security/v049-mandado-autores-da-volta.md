---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mandado-autores-da-volta
commit: 8814cfae8ceb08392c22dfaf15b619f63cebf913
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (E1.1110, PR 1350, cartão PARECER-MANDADO-SEM-AUTORES-DA-VOLTA)

Escopo: o diff `3409eb6f..8814cfae`, lido numa cópia própria de revisão. Os commits de parecer de review e de QA que vêm depois desse head só tocam `docs/reviews/` e `docs/qa/`.

## Gatilhos
Gatilhos: controle do Forge (guarda de conferência de escopo em `bin/forge-check`, parecer como anexo do portão).

## Leitura
- **O furo fecha.** `parecer_mandado_pelo_portao` (`bin/forge-check:3849`) agora tem um `return False` antes de qualquer outra checagem. Ele dispara quando o papel do tipo está entre os autores da volta, ou quando nenhum autor foi lido, e o blob no head não é o do último `parecer conferido` (`parecer_trazido`, `bin/forge-check:2929`). Antes, o parecer que o próprio autor da volta gravava passava como anexo sempre que um brief selado do portão do mesmo papel o mandava, porque a barreira por papel não separa a instância autora da revisora. A condição é a mesma do E50.6 (`bin/forge-check:4010`) e do E1.568 (`bin/forge-check:4247`).
- **Sem caminho de contorno pela entrada.** `autores` vem de `autores_da_volta` (`bin/forge-check:4034`), que lê os `Agente destino` dos briefs selados de `codigo`, e `ultimos` vem de `pareceres_conferidos`, o registro do Jarvis. O autor não consegue esvaziar `autores` para escapar, porque o conjunto vazio falha fechado. Também não consegue fazer o blob bater depois de editar o parecer: o `test_a5` mostra que o blob alterado volta a ficar fora. Quando a função devolve False, o arquivo segue pela cadeia de `elif` (`bin/forge-check:4268` em diante). Todos esses ramos já existiam e têm guardas próprias: o E50.1 com o E50.6, o E62.1, `sem_peso` e o `else` que manda conferir. Nenhum ramo novo ficou alcançável.
- **Resíduo anterior, fora deste delta.** O parecer de um papel que não é autor da volta continua dependendo da barreira de caminho do hook `conformidade`. A escrita no índice sem o caminho na linha de comando é a mesma já registrada no cartão CONFORMIDADE-ESCRITA-NO-INDICE (trilha E63). Este PR não aumenta essa exposição.

## Afrouxa regra?
Não. O único efeito é um `return False` antecipado. O conjunto de casos em que a função devolve verdadeiro só diminui, e nenhum outro ramo de `linhas_de_entrega` foi alterado. Em `bin/forge-testes`, a linha nova acrescenta `test_entrega_mandado_autores` ao mapa `FORGE_CHECK`, então roda mais testes, não menos. A catraca pede o rótulo do dono porque o PR toca `bin/forge-check`, não porque algo foi afrouxado.

## Caminho legítimo recusado
- **Papel que não é autor da volta:** continua anexo sem o conferido (`test_a2`).
- **Papel que também é autor, ou nenhum autor lido:** o parecer passa a valer só depois do `parecer conferido` do Jarvis com o mesmo blob (`test_a3`, `test_a4`). Isso inclui o mandado por brief de outro pedido quando o pedido da conferência não tem brief `codigo` para a branch. É uma recusa deliberada, que tem saída (a conferência), e é a mesma regra do E50.6. Não é regressão de segurança.

## Verificações
- ci: 8814cfae8ceb08392c22dfaf15b619f63cebf913 verde. Nos check-runs desse sha estão em success as 10 partes da suíte, as baterias, os passos, a instalação, a catraca (conferência) e o teto de pulados.
- Testes do delta, um módulo por vez, com `FORGE_SUITE_PROCS=1`: `tests.test_entrega_mandado_autores` (5 testes, OK, ataques 1 a 5) e `tests.test_conferencia_dois_pedidos` (109 testes, OK; o caminho legítimo do mandado não regrediu, inclusive `test_mandado_pelo_portao_de_outro_pedido_da_branch_e_anexo`).
- Mutantes: `tests/mutantes/v049-mandado-autores-da-volta.json` cobre cada termo da guarda e cada argumento novo da chamada. A rodada 6/6 é a do review, e eu não a refiz.

## Riscos aceitos e ferramentas
Nenhum risco aceito. A revisão foi estática, com leitura do código e testes locais. Nenhuma ferramenta de varredura se aplica a este delta, porque não há dependência, segredo nem workflow tocado.
