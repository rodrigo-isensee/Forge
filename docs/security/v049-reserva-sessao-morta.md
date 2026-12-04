---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-reserva-sessao-morta
commit: 0282769a874cea2678521940d5e3f098b49cc2d0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1169, reserva de sessão morta noutro namespace, I-241)

Review da 1.ª rodada no head 0282769a (E1.120). Lido: o diff inteiro de `origin/develop...0282769a` (hooks/agentes.py, as specs de mutantes novas e as realinhadas, tests/test_agentes_namespace_morto.py, o fragmento changelog.d) e os eventos que chamam o hook em hooks/hooks.json.

**Afrouxa: não** (só o registro de outro namespace ganha uma saída nova; o do mesmo namespace segue a prova pelo `kill`). Gatilhos: hook de controle (hooks/agentes.py, teto de agentes, R-TETO).

## Conclusão
- Forjar `vida` ou `pidns` não dá capacidade nova: os dois campos só existem no `agentes.json` do diretório comum do git, que a conformidade protege por papel; quem consegue gravar ali já apaga o registro inteiro, sem precisar da `vida`. O hook grava `vida` só com a hora dele (`carimbar_vida`, hooks/agentes.py:381) e só nos registros do próprio `pidns`.
- Entrada malformada fica do lado seguro: `vida` ausente, booleana, não finita (inclusive o inteiro enorme) ou no futuro não prova nada (hooks/agentes.py:375-378); registro sem `pidns` gravado ou processo sem namespace legível também não (hooks/agentes.py:395-399). Testado em `OutroNamespace` (16 testes, rodados aqui: OK).
- Leitor no sandbox do Bash (`forge-check`, `forge-status`) não dá outro namespace por morto: `proc_proprio` (hooks/agentes.py:362) compara o pid de `/proc/self/stat` com `os.getpid()`. Sonda desta máquina, dentro do sandbox: `/proc/self/stat` deu 3364073 e `os.getpid()` deu 3, ou seja `proc_proprio` False, e o registro fica. O hook, fora do sandbox, é o único que grava.
- Mutantes das duas specs do item rodados aqui, com a carga em 6.58: M1 a M13 morreram (hooks/agentes.py:366 a 400, 448, 720 e 1695).

## Achados
- A1 (recomendado) hooks/agentes.py:1695 · não explorável: ideia (ordem do dono): a vida só se regrava em Agent, Task, SendMessage e SubagentStart/Stop (hooks/hooks.json); com dois containers vivos no mesmo clone, agente com mais de 30 min sem delegação perde a vaga e vira interrompido no outro

## Detalhe dos achados
**A1.** Evidência: `carimbar_vida` roda só dentro de `atualizar_estado` (hooks/agentes.py:1695), e o hook só dispara nos eventos de delegação e de início e fim de agente (hooks/hooks.json:5-32 e 185-215). `VIDA_S` copia o `BATIMENTO_S` de hooks/_maquina.py:25, cujo sentido é "meia hora sem turno nenhum", mas aqui a vida é bem mais rara que um turno. Caminho: não há atacante; é o risco declarado no brief (dois containers vivos no mesmo clone). Uma revisão de 40 min no container A, sem nova delegação, e qualquer delegação no container B: B tira a reserva de A do teto (vaga a mais) e, com brief, a põe em interrompidos, o que convida a relançar um agente que segue vivo (dois escritores na mesma branch). Severidade: baixa (exige o arranjo raro de dois containers no mesmo clone ao mesmo tempo, sem ganho para ninguém). Correção mínima: regravar a vida do namespace num evento por chamada de ferramenta (o batimento que o medir-maquina já faz) ou ler a vida pela maior entre a do registro e o batimento do namespace na máquina. Esforço: P. Dono: tech-lead. Vai a ideias por ordem do dono (recomendado não explorável), não segura o merge.

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito: A1 vai a ideias por ordem do dono, não por aceite de risco.
- ci: 0282769a874cea2678521940d5e3f098b49cc2d0 verde

Run 47264744931 do head 0282769a: baterias, catraca e conferência, instalação python 3.14, suíte 1 a 10 e teto de pulados todos verdes; `bateria (espera parecer)` é o status que espera os pareceres. Ferramentas: leitura do diff, os testes novos e as duas specs de mutantes do item, rodados um por vez nesta máquina; a suíte inteira só no CI.
