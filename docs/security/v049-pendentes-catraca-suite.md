---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pendentes-catraca-suite
commit: 42d6e6e539359f2cfb7575067ead114d25d427bd
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1334, E1.1037)

Rodada 1 no head `42d6e6e5`, base `d5f4827e`. Classe T. Delta: duas specs reancoradas (`tests/mutantes/acelera-p3c-rotulados-funcao-2.json`, guarda C-3 em `tests/catraca.py:1877`; `tests/mutantes/hooks-corpus-rapido.json`, guarda COBERTURA-P6 em `bin/forge-testes:178`), duas linhas a menos em `tests/fixtures/mutantes-pendentes.txt` e o fragmento `changelog.d/v049-pendentes-catraca-suite.md`. Nenhuma fonte, hook ou workflow editado.

## Gatilhos
Gatilhos: controle do Forge (catraca de mutantes declarados e lista de pendentes)

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido no head:
- Guarda C-3 (corte da linha de decisão): o `de` novo aparece uma vez em `tests/catraca.py:1877` (corpo de `neutralizar`); `bin/forge-mutante` dá `morreu · tests/catraca.py:1877`.
- Guarda COBERTURA-P6: o `de` novo `) + VOLTA_UNICA  # COBERTURA-P6` aparece uma vez em `bin/forge-testes:178` (fim da tupla `FORGE_CHECK`) e não depende mais do último módulo da lista; `bin/forge-mutante` dá `morreu · bin/forge-testes:178`.
- Catraca: a lista só encolhe (26 para 24 linhas); `python3 -m unittest tests.test_forge_mutante.ConferirTodas` dá `OK` (10 testes). Não afrouxa regra: nenhuma linha entra na lista, nenhum mutante sai sem morrer.
- Os dois que ficam na lista (pergunta do brief): é a saída certa. Reproduzi as sondas S1 e S2 do PR com specs reancoradas no scratchpad: a guarda C-32b (`str(i)[:200] if c.isprintable()`) dá `sobreviveu · scripts/suite-paralela.py:743`; a guarda HOOKS-CORPUS-RAPIDO da regra larga (`) + VOLTA_UNICA  # v047 E2.567`) dá `sobreviveu · bin/forge-testes:209`. Reancorar sem corrigir o teste gravaria uma spec que confere mas sobrevive, e a lista deixaria de mostrar que essas guardas não têm teste que as mate; mantê-las pendentes deixa a dívida visível e presa à catraca.
- Fora do delta (G1.2, vira cartão e não achado): a guarda C-32b barra caractere não imprimível no id gravado pela suíte paralela (sequência de terminal em relatório). Nenhum teste a mata hoje: `tests.test_suite_paralela.Brinquedo.test_o_id_gravado_so_leva_caractere_imprimivel` procura o escape cru num JSON que o serializa escapado. Caminho realista baixo (exige nome de teste malicioso já no repositório), severidade baixa, mas é guarda sem prova. Cartão ao `qa-engineer`: o teste ler o campo decodificado e então reancorar a spec `tests/mutantes/lote-unico-032-l32-2.json`. A guarda de `bin/forge-testes:209` é equivalente (o `JUNTO_DO_MODULO` já traz os `VOLTA_UNICA` com `test_hooks`): decisão do dono entre aceitar o equivalente ou remover a guarda redundante, cartão ao `tech-lead`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head: todos os checks verdes, exceto `bateria (espera parecer)`, que só fecha depois dos pareceres. Ferramentas: `bin/forge-mutante`, `unittest` (só os testes que o delta toca, `FORGE_SUITE_PROCS=1`); varreduras de segredo e de workflow não se aplicam (o delta não toca código executável, configuração nem pipeline).
