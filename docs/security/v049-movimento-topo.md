---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-movimento-topo
commit: 9861e1e93f47401fce034e302b1bffbdabc9d500
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (movimento --topo, PR 1320, E1.969)

Gatilhos: arquivo de controle (bin/forge-check, escrita do KANBAN.md sob trava)

Escopo lido: o diff `d818a600...9861e1e9` inteiro (bin/forge-check, changelog.d/v049-movimento-topo.md, tests/mutantes/v049-movimento-topo.json, tests/test_sobreposicao_quadro.py).

## Resultado

Aprovado no head 9861e1e9. A mudança só acrescenta uma opção booleana (`--topo`, bin/forge-check:12790) que vira um índice inteiro gerado pelo próprio laço (`enumerate`, bin/forge-check:6494), nunca pela entrada do usuário. Nenhuma superfície nova: o nome do cartão, as colunas e o motivo continuam passando pelo `limpo` de antes; a escrita do quadro segue sob a trava, leitura sem seguir link e troca por temporário com `os.replace` (bin/forge-check:6547-6560, sem mudança).

- Sem `--topo`, o caminho é o de hoje: `topo is None` mantém `tabela[-1] + 1` (bin/forge-check:6538); o histórico grava a mesma linha com e sem a opção (o `topo` não entra em `linha`, bin/forge-check:6500). O arquivo de mutantes da v0481 (AE2, quadro anda) não foi tocado pelo diff.
- Tabela vazia ou ausente: a seção sem tabela segue o ramo `else` de antes (bin/forge-check:6539-6540); tabela só com cabeçalho e separador cai em `tabela[-1] + 1`, que é o mesmo ponto do topo.
- Sem perda nem duplicação: as linhas do cartão saem de todas as seções antes do cálculo dos índices (bin/forge-check:6532-6533); a posição é limitada por `min(..., tabela[-1] + 1)`, sem invadir a seção seguinte.
- Nada afrouxa: nenhuma recusa, trava ou conferência prévia (M2-MOVER-VARIOS, MOVIMENTO-ID-REPETIDO, K170) foi removida ou contornada.

Sonda própria (não prova bloqueante; registro da conferência): 400 quadros aleatórios (seções com 0 a 3 cartões, com e sem tabela), movendo até 3 cartões (incluindo um novo) com `topo` 0, 1, 2 pela `linha_movida`: cada cartão aparece exatamente uma vez, os movidos ficam no topo na ordem dada e o separador da tabela do destino está presente; 0 quadros ruins.

Testes rodados (um por vez, `FORGE_SUITE_PROCS=1`): `tests.test_sobreposicao_quadro.MovimentoTopo` (8 testes, OK) e `tests.test_sobreposicao_quadro.MovimentoVarios` (11 testes, OK). A suíte inteira rodou no CI do head 9861e1e9 (run 48057195569: as 10 partes da suíte, a bateria, a instalação de ponta a ponta e o teto de pulados verdes; pendentes só os portões que esperam este parecer e o rótulo do dono).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Observação fora de bloqueio: numa seção com duas tabelas separadas por texto (formato que o `kanban --gerar` não produz), com 3 ou mais cartões no `--topo` e a primeira tabela curta, a posição pode cair entre as tabelas; o fim da tabela sem `--topo` já tinha o mesmo limite de formato, e não há caminho de ataque (quem escreve o KANBAN.md já tem a escrita do repositório).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff, testes locais da classe tocada e a sonda acima; nenhuma varredura de segredo ou dependência se aplica (o diff não toca dependência, workflow nem configuração).
