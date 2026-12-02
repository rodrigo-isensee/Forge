---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-b-movimento-proximo
commit: af72ae81dae6c9fe02db5098ba3d3d69efc13f41
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048, grupo B (PR 1136: M2-MOVER-VARIOS, MOVIMENTO-ID-REPETIDO, O4-PROXIMO-SO-DO-DONO)

E14.1402, revisão completa do diff `268766eab..af72ae81` (13 commits, 17 arquivos; `bin/forge-check` +75/-25 de código, dois itens dentro do teto de 150 linhas do grupo pela DECISÃO DO DONO de 02/12 05:02).

- ci: af72ae81dae6c9fe02db5098ba3d3d69efc13f41 verde
- o run 46908902422 do sha revisado: `success`; suíte 10/10, instalação, python 3.14, passos e verificações longas verdes; falta só a `catraca`, que espera o rótulo do dono `afrouxa-regra`
- testes afetados rodados no head: `python3 -m unittest tests.test_proximo tests.test_acao_da_reprovacao tests.test_sobreposicao_quadro` → OK
- mutantes por amostra (`bin/forge-mutante --processos 1 --ids`): M6 e M7 (`v048-movimento-varios.json`), O4-M1 e O4-M5 (`v048-proximo-so-do-dono.json`) morreram

## Achados
- A1 (bloqueante) skills/kanban-scrum/SKILL.md:39 · A classe `dono: main|custo|trava|escopo` na Obs só está no changelog e na docstring; as skills mandam a Aguardando o dono sem ela, e o cartão do PR para a main vira passo do Jarvis. Documente o `--motivo "dono: <classe>"`.
- A2 (recomendado) bin/forge-check:6093 · Duas linhas do mesmo ID na mesma seção recusam com "ID em 2 seções (\"Em andamento\", \"Em andamento\")"; contar seções distintas na mensagem ou dizer "linhas".

## Sondas
- S1 · grep -rn 'dono: main' agents skills templates (no head af72ae81) · espera: ao menos uma linha que ensine a classe na Obs · obtido: nenhuma (só changelog.d/v048-grupo-b-movimento-proximo.md:3)

## Parecer
Reprovado por A1, só documentação; o código está correto.

**Movimento (M2-MOVER-VARIOS, MOVIMENTO-ID-REPETIDO).** Todas as recusas (vazio, repetido na chamada, `--titulo` com vários, atributos, coluna, ID em mais de uma linha, cartão fora do quadro com vários, K170 de cada cartão) saem antes da primeira escrita: falha fechada provada pelos testes `MovimentoVarios`, que conferem bytes do quadro e ausência do histórico. O caminho de um cartão só não muda, salvo o ID repetido, que antes fundia as linhas e agora recusa (endurece). O aviso do `mover_no_quadro` depois da escrita segue como antes, por cartão. A2 é só a mensagem (sonda: dois `K-1` em "Em andamento" → rc 1, "ID em 2 seções (\"Em andamento\", \"Em andamento\")").

**Próximo (O4-PROXIMO-SO-DO-DONO).** Bate com a ordem do dono de 28/11 21:44, item 4 ("só me manda main, custo, trava e escopo, e o resto você faz pela sua recomendação"); o afrouxamento está no título do PR. `acao_da_reprovacao` só leva ao dono a classe cuja ação fixa é `dono` (hoje `consentimento`); as demais, repetidas, viram ação do Jarvis com registro. A regex tem fronteira dos dois lados (testes de `dono: custos`, `pre-dono: custo`, `dono: main-extra`) e lê sem acento nem caixa. O ID do quadro sai sem filtro em `cartoes_do_painel`, mas `cmd_proximo` passa toda linha por `sem_controle` antes de imprimir (bin/forge-check:9346), então não há injeção de controle.

**Testes trocados (pedido do brief).** (1) `test_a_mesma_classe_reprovada_n_vezes_no_brief_vai_ao_dono` virou dois: a classe do dono (`consentimento`) segue indo ao dono, e `base` vai ao Jarvis; é a mudança da ordem do dono, não perda de cobertura, e o caso "outra classe conta à parte" ficou. (2) `test_cartao_em_duas_secoes_sai_das_duas` virou a recusa sem fundir (mais estrita) e o comportamento antigo da `linha_movida` segue testado sem IO, que mantém AE21 e AE31 apontados a um teste que os mata. (3) `test_so_leitura_e_bloqueio_do_quadro` ganhou `dono: trava` para seguir bloqueando; a asserção de só leitura não mudou. Nenhuma troca afrouxa além do item 4 rotulado.

**Mutantes.** Cada guarda nova tem mutante (M1 a M12, O4-M1 a O4-M11); os quatro realinhados (M21, M4, AE22, AE35) só acompanham o texto novo, com a mesma troca. **Custo dos hooks.** +553 passos (+0,008%), com vermelho antes do verde no CI do 23eb67ba e a prova em `tests/provas/v0479-corpus-custo.md`, dentro da alçada do time (+0,5%).

**Para a volta (A1):** uma linha em `skills/kanban-scrum/SKILL.md` (linha 39, a espera do dono) e em `skills/kanban-scrum/movimento.md` dizendo que o cartão que de fato é do dono vai com `--motivo "dono: <main|custo|trava|escopo> ..."`, e que sem a classe o `proximo` devolve o passo ao Jarvis. Delta pequeno, só documentação.
