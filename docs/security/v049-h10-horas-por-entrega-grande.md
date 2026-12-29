---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v049-h10-horas-por-entrega-grande
commit: a6bd1c9cafc81e9752cce05832f4646fcb8cc328
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: a linha `grande:` do `voltas --tempo` (PR 1919, E900.571)

Aprovado, sem achado. O diff só acrescenta uma linha de saída, calculada de uma medida que já existia. Texto do histórico não quebra essa linha nem forja outra.

- ci: a6bd1c9cafc81e9752cce05832f4646fcb8cc328 verde

afrouxamento real: não. O diff não toca hook, regra, catraca, `tests/config.json` nem workflow, não remove teste e não muda código de retorno. A linha nova é informativa: a busca em `bin/`, `scripts/`, `hooks/` e `.github/` não achou quem a leia para decidir algo.

## Gatilhos
Gatilhos: nenhum

## Achados

## Sondas

## O que foi conferido
- **Origem dos valores** (`bin/forge_voltas.py:233-242`): `meta`, `alvo`, `dentro` e `no_alvo` são constantes ou `sim`, `nao` e `-`. `minutos` é número formatado ou o `nao-medido:<motivo>` de `horas_da_entrega`. O motivo leva o nome da mãe com `-P<n>` ou o nome estranho já escapado em ASCII visível (`_escapada`). O texto do motivo do movimento não entra na linha.
- **Quebra de linha no histórico**: o leitor da tabela separa em toda quebra, inclusive as Unicode, antes de montar o nome. A sonda pôs cinco quebras (LF, CR, VT, NEL e U+2028) no nome da mãe e no da parte, e uma linha `grande:` inteira no motivo. Com a quebra na mãe, o nome inteiro nem existe e o comando recusa o pedido; nos outros casos sai uma linha `grande:` só, no formato. Nenhuma linha forjada saiu, e o resto da saída ficou igual ao da base.
- **Caractere de direção no nome da parte**: sai escapado, com a comparação em `-`.
- **Nome da mãe**: sai como está no quadro, igual às linhas `resumo:`, `tempo:` e `entrega:` da base. Espaço ou sequência de terminal no nome aparece também na linha nova. Só um arquivo de `docs/pedidos/` com quebra de linha no próprio nome parte a linha, e na base ele já parte a `resumo:`. Quem grava esse arquivo já escreve o histórico e, com ele, os próprios números: não há ganho novo, por isso não é achado deste diff.
- **Sem medida**: parte aberta sai `nao-medido:parte-aberta:<parte>` com `dentro=-` e `no_alvo=-`; nunca vira `sim`.
- **Superfície**: sem arquivo gravado, comando, rede, segredo ou dependência nova. A linha refaz um cálculo já feito para a `entrega:`, sobre a mesma tabela com teto de bytes.

## Provas
- `tests/test_voltas.py` (com os quatro testes novos) e `tests/test_voltas_entrega_ligacao.py`: 58 testes, OK, 1 pulado.
- Sonda local de nomes hostis, base contra head, 18 casos; o caso normal emite uma linha `grande:` no formato esperado.
- CI do head lido uma vez: suíte nas 10 partes, mutação do diff, instalação, verificações longas, teto de pulados e catraca verdes. Pendente só o check que espera o parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do diff, testes do brief e a sonda local; nenhuma ferramenta de varredura foi rodada aqui.
