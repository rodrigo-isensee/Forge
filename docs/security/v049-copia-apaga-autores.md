---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-autores
commit: c4d94a052e1f9e44cd839f024e504d89056eb718
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049-copia-apaga-autores (E1.3230, PR 1645)

Escopo: corte P5a do COPIA-APAGA-AO-ENVIAR, mitigação M14 item (1) do ataque A14 (modelo de ameaças `v049-copia-apaga-ao-enviar.md`). O item (2) do M14 (o M10 no hook `agentes`) é outra etapa e fica fora deste parecer. Diff lido inteiro de 477548e93 a c4d94a052: `bin/forge-copia`, o teste `tests/test_forge_copia_varrer.py` (classe `Autores`), as duas specs de mutante e o fragmento do changelog.

## Gatilhos
Gatilhos: remoção de arquivos no disco do usuário (varrer --apagar --entregues), leitura de estado escrito por agente (agentes.json), controle do Forge.

## Achados

## Sondas

## Detalhe dos achados
M14 (1) cumprida. Evidência: `bin/forge-copia:1036` soma as branches de `retomaveis` às dos vigentes só com `autores=True`; `bin/forge-copia:1041-1057` aplica a forma (id pelo `ID_DE_AGENTE`, `desde` int ou float finito, sem bool, `escrita` lista de textos), o prazo pelo `prazo_do_registro` e as lápides pelo `lapides_vigentes`; `bin/forge-copia:1301` relê com os autores antes do rename (A9); `bin/forge-copia:1363` liga a leitura só no `--entregues`. Testes: `tests/test_forge_copia_varrer.py:1513` (T16a no prazo, fica), `:1518` (lápide, sai), `:1523` (fora do prazo, sai), `:1528` (sete formas inválidas, fica), `:1540` (outra branch, sai), `:1563` (autor gravado entre a primeira leitura e o rename, fica), `:1589` (o varrer do fechar não lê `autores`).

Análise da mudança: ela é monotônica no sentido seguro. O conjunto que segura só ganha branches (`ramos | ...`), e qualquer exceção na leitura de `autores` ou das lápides vira `None`, que segura toda cópia (`bin/forge-copia:1037`, `:1304`). Nenhum caminho novo de apagar: quem escreve o agentes.json não consegue soltar com esta mudança uma cópia que antes ficava. O pior efeito de um `autores` forjado é a cópia ficar no disco (custo de espaço, sem ganho para quem forja).

Sondas locais (passivas, sobre `retomaveis` carregado da cópia de revisão), todas no sentido seguro: `desde` infinito, NaN e booleano levantam ValueError; inteiro enorme levanta OverflowError; lápide com `desde` infinito levanta EstadoIlegivel; `autores` nulo levanta (segura todas); id com quebra de linha levanta; lápide com `desde` em texto ou fora do prazo não mata o autor (fica); sem a chave `autores`, nenhuma branch a mais. Nenhuma prova bloqueante, por isso o bloco `## Sondas` fica vazio.

Observação sem achado: `desde` no futuro mantém o autor retomável indefinidamente, como já faz o `autores_vigentes` do hook. Só segura a cópia (o sentido seguro) e quem o grava já pode registrar um agente vigente com a mesma branch; sem caminho de ataque, não vira recomendação. A divergência com o hook (lá `autores` fora da forma vale vazio; aqui segura todas) é intencional e documentada na docstring: o hook só avisa, o varrer apaga.

Suíte: CI do PR 1645 no head c4d94a052 verde (as 10 partes da suíte, mutação das duas specs do diff, instalação, catraca e bateria; pendente só `bateria (espera parecer)`, que espera este parecer). Rodei local o módulo `tests.test_forge_copia_varrer`: 93 testes, OK.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura estática do diff, sondas locais em processo e o módulo de teste do diff. Lacuna: varredor de segredos e SAST ausentes do PATH nesta estação (não instalados, `R-CUSTO`); o diff não traz credencial nem configuração, e o CI cobre o passo Segredo.
