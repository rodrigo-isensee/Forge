---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissa-aberta
commit: 05bb94709795bf06fc1a6ebcdccc5b8d53243844
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.825, PR 1293, selar recusa a etapa com pergunta ao dono aberta)

## Escopo lido
Diff `237cbcad..05bb9470`, 3 commits: `bin/forge-check` (+20: `premissa_da_pergunta_aberta` e a chamada no `avaliar_brief`), `tests/test_selo_e_entrega.py` (classe `SelarPerguntaAberta`, 3 testes), `tests/mutantes/v049-selar-premissa-aberta.json` (7 mutantes) e `changelog.d/v049-selar-premissa-aberta.md`.

## Conferência
- Requisito (E1.820, parte "pergunta aberta" do cartão BRIEF-SELAR-CONFERE-PREMISSAS): o `brief selar` reprova quando a etapa do `Cobre:` aparece numa pergunta ao dono ainda aberta (`forge_dono.perguntas_do_pedido`, que já descarta a respondida por `DECISÃO DO DONO`). Faz o que foi pedido, sem mais.
- Casa da etapa (`bin/forge-check:10415`): sondei a regex com `Cobre: E1.1`. Casa `E1.1:`, `(E1.1)`, `E1.1.` no fim da frase e `E1.1-E1.3`. Não casa `E1.12`, `E1.10`, `E1.1.3`, `E1.1a`, `xE1.1` nem `PE1.1`. A subetapa e o prefixo não pegam errado. O `Cobre:` traz uma etapa só (o selo já recusa duas), então ler o primeiro token basta.
- Aviso para `tipo=afrouxa-regra` (`bin/forge-check:10420`): está certo para a pergunta do rótulo. A catraca só libera o merge com o rótulo do dono, e o rótulo só vem depois das 3 revisões. Recusar o selo nesse caso travaria os portões que vêm antes do rótulo, sem proteger nada a mais. Mas a chave é o tipo, não o assunto, e no v049 o mesmo tipo também serviu para perguntas que vêm antes do trabalho (A1). Hoje nenhuma pergunta aberta desse formato cita uma etapa: das 3 abertas com `tipo=afrouxa-regra`, só a de 07/12 08:59 cita uma (E1.715), e ela é a do rótulo. Por isso o achado é recomendado, sem gatilho.
- Medida no pedido real: o v049 tem 7 perguntas abertas, e 4 citam etapa (E1.720, E1.689, E1.715 duas vezes). Só a das 08:59 é `afrouxa-regra`. Fora ela, a mudança recusaria o selo de uma volta dessas etapas enquanto a pergunta seguir aberta, que é o efeito pedido.
- Guardas: as 4 linhas de guarda (`:10413`, `:10417`, `:10415`, `:10420`) e as 3 linhas da mensagem têm um mutante cada na spec. Cada guarda tem teste do ramo de falha que lê a saída do `selar`, não a fonte.
- Tamanho (H1): 20 linhas de código, um comportamento.
- Commits: Conventional Commits em português, separados em código, mutantes e ajuste. Fragmento em `changelog.d/` presente.

## Provas do review
- Testes afetados no head: `python3 -m unittest tests.test_selo_e_entrega.SelarPerguntaAberta tests.test_selo_e_entrega.SelarPremissas` deu `Ran 13 tests ... OK`.
- Mutantes de `tests/mutantes/v049-selar-premissa-aberta.json`: `bin/forge-mutante` ficou na fila do R-TETO, atrás de outra tarefa pesada na mesma branch, por mais de 18 min. Apliquei cada troca `de`→`para` numa cópia do head em scratch (`git archive`), uma por vez, e rodei os testes declarados: 7 de 7 mortos, e cada `de` aparece uma vez só na fonte.
- ci: 05bb94709795bf06fc1a6ebcdccc5b8d53243844 verde

## Achados
- A1 (recomendado) bin/forge-check:10420 · só avisar vale para o tipo afrouxa-regra inteiro, mas no v049 esse tipo também cobre perguntas que vêm antes do trabalho (05/12 19:53, exceção ao um pedido por arquivo; 07/12 09:16, liberar a guarda), cuja decisão é a premissa; sugiro só avisar na pergunta do rótulo e recusar nas outras.
- A2 (recomendado) bin/forge-check:10420 · `startswith("tipo=afrouxa-regra")` duplica `forge_dono._tipo` (TIPO_NO_CORPO); usar o leitor do módulo mantém uma fonte só do tipo da pergunta.

## Parecer
Aprovado no head 05bb9470. A regra recusa o que deve: a etapa do `Cobre:` citada numa pergunta aberta, sem confundir subetapa nem prefixo. Os testes e os mutantes provam cada ramo. O aviso para `afrouxa-regra` está certo no caso que motivou a regra (o rótulo), e A1 registra o caso em que ele afrouxa demais, ainda sem gatilho no pedido. Os dois achados recomendados viram cartão depois do merge.
