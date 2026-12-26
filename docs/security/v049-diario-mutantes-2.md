---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-2
commit: 289a25fba185a1a5eced06d1874fbb70edfed713
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049-diario-mutantes-2 (E1.3819, PR 1717)

Gatilhos: nenhum (o diff não toca controle, workflow, dependência nem configuração); parecer pedido pelo brief, porque as specs provam guardas de `bin/forge-check`.

afrouxamento real: não. Nenhuma guarda, regra, lista ou limiar mudou; nenhum mutante foi retirado, isentado ou declarado equivalente, e os trechos `de` e `para` são os mesmos da base. O teste mudado só ganhou uma asserção.

## O que foi lido
O diff inteiro de `29987a37..289a25fb`: quatro specs de `tests/mutantes/`, uma linha em `tests/test_acao_da_reprovacao.py` e o fragmento do changelog. Li também as guardas citadas em `bin/forge-check` e os testes que passam a prová-las.

## Alguma guarda ficou com prova mais fraca?
Não.

- **Conflito na resolução do merge** (`bin/forge-check:861`, barra a linha posta às escondidas na resolução): citava dois módulos; agora cita um teste só, `tests/test_portao_diff_proprio.py`, `test_conflito_no_changelog_resolvido_com_linha_nova_invalida`. A lista encurtou, mas o teste exercita o lado perigoso: com a guarda negada, o parecer passaria a valer com a linha a mais.
- **Parecer desatualizado sem base** (`bin/forge-check:1035`): agora cita `test_sem_base_continua_estrito`, que exige o motivo `desatualizado:`. Também é o lado perigoso.
- **Base-sha aceito como Desde** (`bin/forge-check:3323`, em `placar.json` e `pn6-base-recusada.json`): o teste citado não existia, então não havia prova. O novo confere o rc e a saída exata do `entrega`. A recusa do Desde indevido segue com os mutantes próprios de `pn6-base-recusada.json`, intocados.
- **Contagem da reprovação repetida** (`bin/forge-check:7386` e `:7389`, em `v0441-o1-acao.json`): o nome citado não existia. A asserção nova (`tests/test_acao_da_reprovacao.py:101`) prova que uma classe não soma na outra, o que o teste antes não conferia.

Nos dois primeiros casos, sob o mutante a função devolve None e o teste cai por erro de tipo, não por asserção. Para a segurança a prova basta: None ali quer dizer "parecer vale", justamente o resultado que a guarda impede. A forma do teste fica com o QA.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito e nenhum achado, logo nada explorável a relatar.

Mutação: os quatro jobs `mutação (specs do diff)` do run 51574640813 saíram verdes, um por spec mudada; o job reprova mutante vivo (rc 1) e inválido (rc 2). Na máquina, o `forge-mutante` recusou por carga e nada rodou. Testes citados, rodados aqui no head: 31 verdes. Suíte inteira: a do CI.
- ci: 289a25fba185a1a5eced06d1874fbb70edfed713 verde

Lacuna: a ferramenta de varredura de segredo não está no ambiente; li o diff inteiro e ele não traz segredo.
