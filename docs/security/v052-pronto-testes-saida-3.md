---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-pronto-testes-saida-3
commit: f5495c08fc7bb5dfe71aebe25b559df8514ede16
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052 (PR 2092, E900.1751)

Escopo: diff `aafe24463..f5495c08f`: `bin/forge_pronto.py` (`VIOLACAO` e `conferir`), os testes novos, as duas specs de mutante e o fragmento. 1.ª rodada.

- ci: f5495c08fc7bb5dfe71aebe25b559df8514ede16 verde

## Gatilhos
Gatilhos: controle do Forge (portão de entrega do autor `forge-check pronto`), espera do rótulo do dono (R-CONFORMIDADE).

## Achados
- A1 (recomendado) bin/forge_pronto.py:98 · não explorável: a saída 3 dos próprios testes com uma linha em forma de violação ainda aparece como espera. O código fica 3, nunca 0, e o CI roda a suíte à parte. Mesmo conserto do A2 do code review: ler a linha final do `desfecho`.
- A2 (recomendado) bin/forge_pronto.py:103 · não explorável: o fim da saída do passo vai ao stderr sem escapar controle de terminal, igual na base e fora do diff. Quem escreve ali já roda código na máquina; o código de saída e as linhas `pronto:` do stdout não mudam. Escapar o controle.

## Sondas
- S1 · passo testes sai 3 com texto que imita `pronto: tudo passou` · espera: 1 · obtido: 1 (na base, 3)
- S2 · passo testes sai 1 ou por sinal (-9), com linha de violação na saída · espera: 1 · obtido: 1 nos dois
- S3 · passo testes sai 3 com a violação recuada, colada a outro texto, ou depois de ESC · espera: 1 · obtido: 1 nos três
- S4 · passo testes sai 3 com uma linha de violação · espera: 3, nunca 0 · obtido: 3
- S5 · outro passo sai 3 com violação na saída · espera: 1 · obtido: 1
- S6 · VIOLACAO sobre uma linha `R-` seguida de 5 milhões de `A` · espera: menos de 1 s · obtido: 0,188 s
- S7 · VIOLACAO sobre 1 milhão de linhas `R-A` · espera: menos de 1 s · obtido: 0,103 s
- S8 · violação com ESC dentro, saída 3 · espera: stdout sem ESC e código 3 · obtido: stdout sem ESC e código 3; o ESC sai só no stderr, como na base (A2)

## Detalhe dos achados
Aprovado, sem bloqueante.

**Nenhum texto leva o pronto a 0.** O 0 exige que todo passo saia 0 (bin/forge_pronto.py:102-104 e 119). A `VIOLACAO` só é lida depois de `rc == 3` e do nome do passo (linha 98), e só escolhe entre espera (3) e reprovado (1). Sondei dez textos com sete códigos de saída, com o passo simulado, no head e na base: só a saída 3 mudou, e sempre de 3 para 1.

**Nenhuma reprovação some.** Saída 1 e morte por sinal seguem reprovadas com qualquer texto; reprovada vence não verificável, que vence a espera. No `forge-testes`, teste vermelho com a catraca no plano sai 1 (bin/forge-testes:1238). Resta o A1, limite já escrito no PR: muda o rótulo da linha, não a deixa passar. A conferência da entrega só aceita o pronto em 0 (bin/forge-check:13581).

**Espera real preservada.** A catraca imprime cada violação no começo da linha (tests/catraca.py:3230 e 3239) e o `forge-testes` a repassa. Se algo a colar em outro texto, o passo reprova: falha fechada.

**A expressão não trava.** É ancorada no início da linha, com uma só repetição, de classe que não contém `:` nem quebra de linha: custo linear (S6, S7). Ela só procura; não imprime nada, e o estado mostrado é texto fixo mais o código.

**A1.** Caminho: um teste da própria branch encerra com 3 e imprime a linha; quem roda lê "espera". Ganho: nenhum, pelo código 3 e pelo CI. Severidade: informativa. Esforço: P. Dono: tech-lead.

**A2.** Caminho: a saída de um teste leva controle ao terminal de quem roda o pronto. Ganho: só aparência, para quem já executa código ali. Severidade: informativa. Correção mínima: escapar o controle na linha 103, mantendo a quebra de linha. Esforço: P. Dono: tech-lead.

**afrouxamento real: não.** A catraca aponta só `bin/forge_pronto.py`, arquivo protegido. A mudança estreita a espera: casos que saíam 3 passam a sair 1, e nenhum passa a sair 0.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei leitura estática, as sondas acima, os 49 testes de `tests.test_forge_pronto` (OK) e o CI do head (24 check-runs em sucesso, 5 pulados; mutação das duas specs verde). Faltam no PATH o gitleaks e o Semgrep; o diff não toca segredo nem workflow.
