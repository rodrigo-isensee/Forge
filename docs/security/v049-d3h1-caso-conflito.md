---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-d3h1-caso-conflito
commit: 6636cf5be3e2d6a0708a1dbcf3af04995a43e334
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049 (E1.2478, PR 1555)

Escopo: diff `dac4e3ba..6636cf5b` (3 arquivos): teste novo em `tests/test_catraca.py:716-720`, o mesmo teste declarado como matador da guarda `tests/catraca.py:866` em `tests/mutantes/v0480-d3-teste-enfraquecido-8.json:13` e o fragmento do changelog. Nenhuma linha de `tests/catraca.py` (o controle) muda.

## Gatilhos
Gatilhos: controle do Forge (catraca de teste afrouxado, R-CONFORMIDADE), cobertura de mutante da guarda.

## Achados

## Sondas

## Detalhe dos achados
Pergunta da etapa: o teste novo abre caminho para afrouxar sem o rótulo? Não.

- **O que o teste fixa:** conflito no `merge-tree` entre a versão aprovada e a develop recua à aprovada crua (`tests/catraca.py:877-880`); se a branch resolve o conflito adotando o valor que a develop já tem, o teste não entra em `da_branch` (`tests/catraca.py:863`, que mede contra a base) e a volta não barra. É o comportamento já existente; o PR só o prende.
- **Caminho de abuso considerado:** autor aprovado quer trocar o valor esperado depois da aprovação, sem o rótulo. Pelo caso novo, o único valor que passa é o idêntico ao da develop, que já é o padrão do alvo do merge e passou pelo próprio portão quando entrou: diante da develop, nada se afrouxa. Qualquer outro valor na resolução do conflito barra, e isso segue preso pelo teste irmão `tests/test_catraca.py:709-714` (resolve com outro valor, espera 1 violação). A perda dura (apagar, pular, esvaziar, tirar asserção) é medida contra a base sem depender da aprovação (`tests/catraca.py:861-862`) e não é tocada.
- **Mutante:** com a guarda de `tests/catraca.py:866` reduzida a `]` (troca declarada no JSON de mutantes do diff), rodei numa cópia descartável o teste novo e o irmão estrito: o novo falha (1 violação onde espera nenhuma), o irmão passa. O teste mata a troca e não depende de afrouxar o estrito.
- **Teste e CI:** `python3 -m unittest tests.test_catraca.TestesAfrouxados` local: 28 testes OK. CI do head 6636cf5b: suíte 10/10, bateria, catraca, catraca (conferência), instalação, mutação (specs do diff) verdes; `bateria (espera parecer)` pendente, como o brief prevê.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: leitura do diff e do controle, unittest local, mutante aplicado à mão numa cópia descartável (o `forge-mutante` recusou rodar pelo teto de carga da máquina, sem executar nada). Varredura de segredos não se aplica (diff sem configuração nem credencial).
