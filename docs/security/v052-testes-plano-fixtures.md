---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-plano-fixtures
commit: 746243db5141a775040af96e266b23c48663dadc
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052 (o plano local e o arquivo de exemplo mudado, E900.1544)

## Rodadas anteriores
- c48b70c061e437ce03efe214afa463fe4bc665af: reprovado, com A1, A2 e A3, fechados na rodada seguinte.
- af1342f67d520701a45f8fb521d681b2c7163aaf: reprovado só pelo A4 (bloqueante): a guarda contra módulos que se importam tinha ficado sem prova, e a mutação do CI reprovava o head.

## Rodada atual
Aprovado. O A4 está fechado e o conserto não trouxe defeito novo.

Delta lido: af1342f67..746243db5, um commit, uma linha a mais em `tests/test_testes_plano_fixtures.py`. Nenhum arquivo do domínio mudou; `bin/forge-testes` é o mesmo da rodada anterior, e as medidas dela não foram refeitas.

- ci: 746243db5141a775040af96e266b23c48663dadc verde

## Gatilhos
Gatilhos: nenhum da lista por caminho; parecer exigido pela classe C (`bin/forge-testes`, sensível da catraca).

## Achados

## Sondas

## Detalhe dos achados
**A4 fechado.** O teste da guarda agora confere também um laço de importação em que nenhum dos dois módulos lê a fixture, e exige que o módulo fique fora do plano (`tests/test_testes_plano_fixtures.py:90`). Sem a guarda (`bin/forge-testes:834`), a recursão sem fim cairia no tratamento de `bin/forge-testes:878`, o módulo entraria por dúvida e o teste falharia.
- Prova: o check de mutação da spec `tests/mutantes/v052-testes-plano-fixtures-2.json`, vermelho na rodada anterior, passou no head novo. Ele reprova com qualquer mutante sobrevivente, e a spec não mudou.
- As outras cinco specs do diff também passaram.

**Nada enfraqueceu.** A conferência antiga do mesmo teste continua, nenhum teste saiu nem foi pulado, e nenhuma spec de mutantes mudou no delta. O módulo de teste do diff, 16 testes, está verde na cópia de revisão.

afrouxamento real: nenhum

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do delta e da guarda, o módulo de teste do diff e os checks do PR. A spec de mutantes não rodou aqui, porque a ferramenta recusou por CPU da máquina: vale o check do CI no mesmo head, lido pelo resultado, sem o log. A suíte inteira também é a do CI.
