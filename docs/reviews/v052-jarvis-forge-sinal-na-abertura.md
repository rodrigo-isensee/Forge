---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-jarvis-forge-sinal-na-abertura
commit: 918d1253d4f2092678d7a2b4e07df248d591732e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052 (PR 1811, sinal na abertura do `jarvis-forge`)

Etapa E900.486, segunda rodada, no head 918d1253d4f2092678d7a2b4e07df248d591732e. Delta lido: 9ddcf72f042d31ebfd2089e715906de1a2a77073..918d1253d4f2092678d7a2b4e07df248d591732e, só `tests/test_jarvis_forge_sinal.py` e a especificação de mutantes. O resto vale do parecer da primeira rodada (E900.454).

## Parecer
Aprovado. O bloqueante da primeira rodada está fechado: o teste não sorteia mais o instante do sinal, e a falta do subshell em um só ramo reprova sempre nas mesmas posições. Ficam dois ajustes recomendados, que não devolvem a entrega.

- ci: 918d1253d4f2092678d7a2b4e07df248d591732e verde

## Respostas ao brief
- **O A1 anterior está fechado?** Sim. Cada ramo (com e sem token) tem varredura própria, com HUP e TERM, e cada um tem o seu mutante. Medido aqui com TERM: sem o subshell só em um ramo, o atalho esperou o `claude` nas posições 26 a 30, em cada ramo, e o outro ramo ficou como no head. O check de mutação do CI passou.
- **O A2 anterior está fechado?** Sim, no que pedia: não há mais teto de tempo cortando a amostra, a varredura vai até a chamada que cria o processo, e menos de 5 posições reprova. O número 5 ficou menor que a janela tolerada (A3).
- **Aceitar o `claude` aberto nas 6 últimas posições esconde defeito?** Não encontrei defeito que o teste antigo pegasse e que a suíte deixe passar. A troca de critério é justa e está declarada no corpo do PR: o limite de 3 era para um resto raro por sorteio; com o sinal forçado, o resto sai em toda varredura (2 posições com HUP, 4 com TERM). O atalho que espera o `claude` não é tolerado em posição alguma. Plantei um `claude` que ignora HUP e TERM: a varredura não o distingue do head, mas `test_hup_e_term_no_grupo_com_o_claude_aberto_encerram_tudo` o reprova nos dois sinais.
- **O que a varredura deixou de cobrir?** O instante entre a criação do processo e o início do `claude`, que o sorteio às vezes alcançava. Ela para na entrada da chamada que cria o processo. Com o `claude` já aberto, os outros casos cobrem.
- **Sem ptrace?** Reprova. Com a chamada negada (simulada), os 4 subtestes deram erro, nenhum pulado. Em arquitetura fora da tabela, a leitura do código indica erro de chave, também sem pular; esse caso não foi executado.
- **Afrouxamento real:** não. Nenhuma guarda, regra ou teste saiu; a especificação ganhou um mutante, o do ramo com token.

## Achados
- A3 (recomendado) tests/test_jarvis_forge_sinal.py:77 · O mínimo (5) é menor que a janela tolerada (6): com até 6 posições, a conferência da linha 283 nunca reprova. Hoje são 10 posições e o resto só aparece nas 4 últimas. Exija mais posições que a janela, ou reduza a janela, e imprima as posições toleradas.
- A4 (recomendado) scripts/jarvis-forge:498 · O sinal que cai na criação do processo ainda deixa o claude aberto, toda vez que forçado ali (2 posições com HUP, 4 com TERM). O corpo do PR só dá a taxa por sorteio e diz causa desconhecida. Registre o fato no corpo e o limite no comentário.

## Evidência
- Medição por posição, com a classe do próprio teste, uma sessão por posição, bash 5.3.9, carga entre 11 e 31 em 4 CPUs:

| Atalho | Sinal | Varreduras por ramo | Posições | `claude` aberto, atalho morto | Atalho esperou o `claude` |
|---|---|---|---|---|---|
| head | HUP | 1 | 2 a 11 | 10 e 11 | nenhuma |
| head | TERM | 2 | 2 a 11 | 8 a 11 | nenhuma |
| sem o subshell nos dois ramos | HUP | 1 | 2 a 30 | nenhuma | 26 a 30 |
| sem o subshell em um ramo (o ramo alterado) | TERM | 1 | 2 a 30 | nenhuma | 26 a 30 |

- Provável causa do A4, por inferência: o bash segura o sinal enquanto cria o processo, e o filho não herda sinal pendente; o atalho morre e o `claude` segue. Não a isolei num teste próprio.
- `gh pr checks 1811`: todos concluídos e verdes, com as 10 partes da suíte, a instalação e as duas mutações; pendente só o check que espera o parecer.
- Uma medição local passou do limite de tempo e perdeu a saída; foi refeita em blocos menores, e só estes contam. O módulo inteiro e a mutação não foram rodados aqui: valem os do CI.

Limites: não medido com o `claude` real, tmux nem terminal de verdade, nem em outra versão do bash fora do CI.
