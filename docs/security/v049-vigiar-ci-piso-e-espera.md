---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-vigiar-ci-piso-e-espera
commit: e6e6d153d884625f748fc208ee49c9e5774e1edf
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049, E1.4129 (PR 1840)

Aprovado, com três recomendações que não abrem volta. O PR fecha os dois defeitos que se propôs a fechar: o verde com ruleset vazio e proteção não lida, e a espera sem fim. Restam três caminhos em que o vigia diz verde sem ter visto todos os obrigatórios; os três já existiam na develop, e em nenhum o verde libera o merge, que é o GitHub quem barra.

Gatilhos: CI/CD (leitura do resultado dos checks exigidos; `bin/forge-vigiar-ci`).

- ci: e6e6d153d884625f748fc208ee49c9e5774e1edf verde

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:355 · não explorável: o GitHub barra o merge sem o exigido. Ruleset preenchido e proteção não lida: `fim=verde` e 0, com a dúvida só em stderr (reproduzido); o guia não cita o caso. Correção: dizer na linha do verde que a proteção não foi lida, e no guia.
- A2 (recomendado) bin/forge-vigiar-ci:332 · não explorável: o GitHub barra o merge pela base nova. Os exigidos são lidos uma vez: se a base do PR muda durante a espera, o verde sai pela lista da base antiga (reproduzido). Correção: reler os exigidos quando `baseRefName` muda.
- A3 (recomendado) bin/forge-vigiar-ci:127 · não explorável: o GitHub barra o merge. Regra de ruleset que exige workflow (`workflows`) conta como regra sem exigido: com a proteção lida como inexistente, sai `fim=verde` (reproduzido). Correção: tratá-la como exigido desconhecido (`fim=incerto`).

## Sondas

## Detalhe dos achados
Os três têm severidade baixa, esforço P e o autor do PR como dono. São anteriores a este PR.

**A1: é aceitável deixar só o aviso?** Sim, por três motivos:
1. O vigia informa, não autoriza. Se a proteção clássica exige um check que ele não viu, o GitHub recusa o merge. O dano é uma tentativa perdida, não um merge indevido.
2. Trocar por `fim=incerto` daria 4 em todo PR de projeto com ruleset e token sem admin, mesmo sem proteção clássica nenhuma: para esse token as duas situações podem ser iguais. Um alerta que sempre toca deixa de ser lido.
3. No Forge o caso não ocorre: li hoje o ruleset da develop, que traz os três obrigatórios, e a proteção clássica responde `Branch not protected`.

A ressalva é a visibilidade: quem lê só a linha `fim=` ou o código de saída não vê a dúvida. O mesmo vale para `--exige` com ruleset vazio e proteção não lida: o verde passa a depender de quem digitou a lista, como o guia pede.

**A2.** O caminho é um PR com a base trocada enquanto o vigia roda. A sonda leu a base antiga na 1.ª leitura e outra na 2.ª, e saiu verde sem consultar as regras da nova.

**A3.** Só afeta projeto que usa esse tipo de regra; a develop do Forge não usa.

## Respostas às perguntas
Sonda local, com as respostas do GitHub trocadas por falsas:

| Caso | Resultado |
|---|---|
| ruleset vazio, proteção não lida (com ou sem regra de workflow) | `fim=incerto`, 4 |
| ruleset preenchido, proteção não lida | `fim=verde`: A1 |
| exigido repetido, um deles vermelho | `fim=vermelho`, 1 |
| exigido ausente, nada em andamento | `fim=incerto`, 4, na 40.ª leitura |
| exigido ausente, um check que não termina | `fim=incerto`, 4, na 720.ª |
| alterna entre parado e em andamento, ou entre parado e vazio | `fim=incerto`, 4, na 720.ª |
| `mergeable` sempre UNKNOWN | `fim=erro`, 2, na 10.ª |
| nenhum check | `fim=erro`, 2, na 20.ª |

1. **Ainda há espera sem fim?** Não achei. Toda volta sem veredito soma na conta total (`bin/forge-vigiar-ci:363`), que nada zera. As 6 h valem no intervalo padrão e com o `gh` rápido: cada leitura pode levar até 120 s a mais (`:83`), então o pior caso é maior, mas finito.
2. **O guia `skills/esperar-estado/envio-longo.md`, fora dos arquivos do brief do autor:** a mudança é necessária e certa. O texto antigo dizia que a espera não tem teto, o que ficou falso com este PR, e é por esse guia que o vigia é lançado. Os números, o código 4 e o pedido de `--exige` batem com o código e com a sonda. Só falta o caso de A1.
3. **Afrouxa algum controle?** Não. Nenhum check deixou de ser exigido, e a única saída trocada foi de verde para `fim=incerto`. Não achei script, hook nem workflow que leia o código de saída do vigia. O nome do check e o da base saem escapados na linha nova, sem como forjar uma linha `fim=`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI lido no commit revisado: tudo o que rodou terminou verde, inclusive as 10 partes da suíte, a instalação e as três specs de mutação deste PR; o único pendente é o status que espera os pareceres. Aqui rodei só `tests/test_vigiar_ci.py` (66 testes) e `tests/test_vigiar_ci_manifesto.py` (8), todos verdes, e a sonda. A varredura de segredos não foi rodada por mim: o diff, lido inteiro, não traz credencial.
