---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissa-aberta
commit: 05bb94709795bf06fc1a6ebcdccc5b8d53243844
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (BRIEF-SELAR-CONFERE-PREMISSAS, pergunta aberta, PR 1293, E1.827)

Gatilhos: controle do Forge (`bin/forge-check`, `brief selar` via `premissa_da_pergunta_aberta`, chamada em `avaliar_brief`).

- ci: head 05bb9470: suíte 10/10, baterias, instalação, teto de pulados e `catraca (conferência)` verdes (runs 47852420639 e 47852788537). O `catraca` vermelho do run 47852420499 é da 1.ª conferência do texto do PR (linha `Rótulo:` do corpo), refeita verde no run 47852788537; não é de segurança. `bateria (espera parecer)` e `catraca (espera rótulo)` esperam este parecer e o rótulo do dono.
- delta lido: `git diff 237cbcad..05bb9470`: `bin/forge-check` (+20: a função nova e a chamada), testes `SelarPerguntaAberta`, mutantes e fragmento do changelog. Só leitura do pedido já carregado: nada de rede, de subprocesso nem de escrita nova. Expressão com a etapa escapada e sem retrocesso (200 mil `E1.` em menos de 10 ms).
- rodado aqui: 10 sondas locais sobre o harness de `tests/test_selo_e_entrega.py` (pergunta com bullet, prefixo `- data:`, ponto final, duas abertas e uma decisão, decisão anterior à pergunta: todas recusam o selo como esperado); as que passam viram A1, A3 e o cartão abaixo.

## Achados
- A1 (recomendado) bin/forge-check:10415 · a etapa em minúscula na pergunta aberta (`"e1.1: f ou g? 1a) f 1b) g"`, Cobre E1.1) não casa e o selo passa: rc=0, sem premissa. Correção: compilar a expressão ignorando a caixa; teste com a grafia minúscula.
- A2 (recomendado) bin/forge-check:10420 · não explorável: `startswith("tipo=afrouxa-regra")` aceita `tipo=afrouxa-regrax` e só avisa; só por linha escrita à mão (o `forge-dono` recusa tipo fora da lista), e quem a escreve poderia omitir a pergunta. Cartão: comparar o token inteiro do tipo.
- A3 (recomendado) bin/forge-check:10420 · o tipo é escolhido por quem pergunta: pergunta de negócio da etapa gravada `tipo=afrouxa-regra` (o `forge-dono` aceita qualquer literal com esse tipo) só avisa e sela (rc=0). Correção: a exceção só quando o literal fala do rótulo (`rótulo` ou `afrouxa-regra`).

## Sondas

## Detalhe dos achados
A1. Evidência: `bin/forge-check:10415` sem ignorar caixa. Sonda: pedido com `PERGUNTA AO DONO (2026-01-02 09:00): tipo=duas-leituras → "e1.1: f ou g? 1a) f 1b) g"` e brief `Cobre: E1.1`: `brief selar` rc=0, nenhuma linha `premissa:`. Caminho: quem registra a pergunta grafa a etapa em minúscula (descuido ou de propósito) e o brief da etapa é selado antes da DECISÃO DO DONO, o que o controle existe para barrar. Severidade baixa. Correção mínima: flag de ignorar caixa na compilação da linha 10415 e um caso no `SelarPerguntaAberta`. Esforço P. Dono: autor da E1.820. Outras grafias (`E 1.1`, `etapa 1.1`) também passam; ficam fora da correção mínima por não serem a forma de etapa do Forge.

A2. Evidência: `bin/forge-check:10420`; sonda com `tipo=afrouxa-regrax` deu `aviso: premissa:` e rc=0. `recusa_da_pergunta` (`bin/forge_dono.py:149`) recusa o tipo fora de `TIPOS_DA_PERGUNTA`, então só a edição à mão do pedido chega aqui, e ela já poderia apagar a pergunta. Severidade informativa. Correção: casar `tipo=afrouxa-regra` seguido de fim de token (`(?![\w-])`). Esforço P. Dono: autor da E1.820, por cartão.

A3. Evidência: `bin/forge-check:10420` decide pelo tipo; `recusa_da_pergunta` (`bin/forge_dono.py:149-162`) só confere que o tipo é da lista e que há opções. Sonda: `tipo=afrouxa-regra → "E1.1: f ou g? 1a) f 1b) g"` (sem nada de rótulo) deu só `aviso:` e rc=0. Caminho: o agente que pergunta e o que sela são o mesmo papel; classificar a dúvida de negócio como `afrouxa-regra` (por erro de categoria ou para seguir) tira a recusa. Severidade baixa. Correção mínima: `so_avisa` só com o tipo `afrouxa-regra` e o literal citando `rótulo` ou `afrouxa-regra` (sem acento e em minúsculas); teste com a pergunta de negócio marcada `afrouxa-regra` reprovando. Esforço P. Dono: autor da E1.820.

Cartão (fora do delta, G1.2): `_respondida` (`bin/forge_dono.py:561`) fecha a aberta mais recente com qualquer DECISÃO sem citação que venha logo depois, mesmo de outro assunto. Sonda: pergunta sobre E1.1 às 09:00 e `DECISÃO DO DONO (2026-01-02 10:00): "pode apagar a branch velha"`: selo rc=0, sem premissa. Herdado por este controle e pelo `abertas`; é a melhoria vista do autor. Correção: sem citação, só fechar se a decisão trouxer a opção (`1a`) ou a etapa da pergunta; senão, manter aberta (mostrar a mais é o lado seguro). Esforço M. Dono: autor de `forge_dono`, por cartão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, sondas locais sobre o harness dos testes, medição de tempo da expressão. Varredura de segredos e de workflows não se aplica (o delta não toca workflow, dependência nem segredo).
