---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-anotar-historico-sem-decisao
commit: 1b0f68bddd32f8da97d51b4d1fa45413ed903bec
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (o `anotar` recusa no Histórico o que seria lido como decisão do dono, PR 1716)

Etapa E1.3811, sobre a entrega da E1.3792. Lido o diff inteiro contra a base 37001bbcf: `bin/forge-check` (+4), `bin/forge-testes` (+1), o teste novo, a spec de mutação e o fragmento do changelog.

## Achados
- A1 (recomendado) bin/forge-check:7201 · A união dos dois leitores está escrita na própria condição e se repete em `hooks/conformidade.py` (`linhas_de_decisao`) e no teste novo. Uma função única no `forge-check` evitaria que um leitor novo entre num lugar e falte no outro. Vira cartão.

## Parecer
Aprovado, com um recomendado que não devolve a entrega.

### Faz o que a etapa pede?
Sim. A linha é conferida já montada, com a hora na frente, como os leitores a verão. A recusa sai com código 2, antes de qualquer gravação, e diz como registrar a decisão pelo tipo próprio. Um comportamento, 5 linhas de código. O tipo `decisao` não muda.

### Os dois leitores cobrem todos os da fábrica, ou há um terceiro?
Para reconhecer uma decisão, há só duas regras: `e_linha_de_decisao` (`bin/forge-check`) e `LINHA_DO_REGISTRO` (`bin/forge_dono.py`). Os outros lugares que procuram a frase, um a um:
- `hooks/conformidade.py`: usa as mesmas duas regras (a primeira copiada, com teste de paridade; a segunda carregada do `forge_dono`). A `LINHA_PROTEGIDA` não alcançou, na sonda, linha que as duas deixem entrar.
- `DECISAO_DO_REGISTRO` (`bin/forge-check:9780`): parte do mesmo começo de linha e é mais estreita.
- `hooks/meta.py:66`: tem expressão própria, mas só aceita a frase logo no começo da linha ou depois do marcador. A linha do `anotar` traz a hora antes, então nunca casa.
- `bin/forge_governanca.py:51`: conta menções no Histórico, também no meio do texto, só para estimar os minutos de espera do dono. Não reconhece decisão nem libera nada, e já era assim; fica fora desta recusa.

### A recusa usa uma só função, sem segunda lista?
Não é uma função só: são os dois leitores existentes, unidos na condição. Também não há segunda lista nem expressão nova: a recusa chama as regras que a leitura usa, então mudança numa delas vale nos dois lados. Falta só dar nome a essa união (A1).

### Há afrouxamento real?
afrouxamento real: não. O diff só acrescenta uma recusa; nenhuma recusa anterior saiu, mudou de ordem ou de código de saída. O rótulo é pedido porque `bin/forge-check` é arquivo protegido.

### Testes e mutantes
- `tests/test_anotar_historico_sem_decisao.py` no head: 15 testes, OK.
- Sonda própria, num pedido de mentira em pasta temporária: 6342 textos gerados, cada um gravado pelo `anotar` e relido pelos leitores do `forge-check`, do `forge_dono`, do `conformidade` e pela expressão do `meta`. Entraram 4935 e nenhum foi lido como decisão; 1407 foram recusados sem nada gravado, e nenhuma recusa nova atingiu texto que nenhum leitor contaria.
- Os seis mutantes declarados cobrem as duas metades da condição, a ausência do `forge_dono` e o código de saída. A mutação da spec está verde no CI; não a refiz aqui.

- ci: 1b0f68bddd32f8da97d51b4d1fa45413ed903bec verde
Run 51570025748: suíte 1-10/10, instalação, verificações longas e mutação verdes. Pendentes só a `bateria`, que espera os pareceres, e a `catraca`, que espera o rótulo do dono.
