---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-espera-vencida
commit: 9f40ad6664c98d947d9651cfba55b615ab5c87b7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049-copia-selar-espera-vencida (E1.3505, PR 1685)

## Achados
- A1 (recomendado) bin/forge-copia:930 · reproduzido: apagar a espera com o clone ainda em curso para no meio, o para_espera termina e grava o manifesto da árvore furada, e a rodada seguinte a promove com âncora (4 de 24). Só com vista de mais de 1 h; hoje nada cria espera. Corrigir antes de religar ESPERA_AUTOMATICA
- A2 (recomendado) bin/forge-copia:1041 · reproduzido: a vista nascida com a espera em escrita segue valendo depois do registro.json; com 8 dias de vista, a espera completa e boa sai no primeiro EIO ou ENOSPC, sem prazo para o erro passar. Sugestão: recomeçar a vista quando o registro aparece

## Parecer
**Aprovado.** O código faz o que a tabela da P4.1 do desenho pede, em um comportamento (`bin/forge-copia` +44 −6). Os dois achados não têm gatilho no que está no ar: `ESPERA_AUTOMATICA` é falso (`:673`), e só os testes chamam `para_espera`. **Condição para religar a criação automática: A1 corrigido.**

**Afrouxamento real: não.** Nenhuma regra, invariante ou trava sai ou enfraquece. Vencer só leva a apagar, nunca a promover. O mutante M7 de `v049-copia-selar-seco.json` só acompanha a linha que mudou.

## Os 7 dias da falta de declaração no `instalar.json`: prazo certo
O desenho não cita o caso; aceito a escolha do autor, e não deve ficar para sempre.
- O defeito é da vigente, não da espera: uma versão nova da fábrica pode trazer a declaração, e a espera promove. Apagar na rodada tiraria essa chance; 1 h não a daria.
- `para_espera` não confere se a stack declara `conferencia` e `ausentes`. Sem prazo, uma stack que nunca declara deixaria uma espera por chave, cada uma segurando os blocos dela.
- É a mesma classe de "só um dos dois": defeito de fora da espera, que pode sumir. A linha da recusa diz o que falta em toda rodada até lá.

Recomendo ao arquiteto pôr essa linha na tabela da P4.1.

## A espera viva que sai cedo demais
Sondas minhas, com o `deps --selar` real, HOME e estado temporários; o relógio foi trocado por gancho no processo ou pela data da vista.

| Caso | Resultado |
|---|---|
| relógio 2 h atrasado na rodada, ou vista 3 dias no futuro | a espera fica (erra para o lado seguro) |
| relógio 2 h adiantado na rodada | a espera sem registro sai antes de 1 h real |
| vista nascida com o relógio 2 h atrasado, já corrigido | a espera sai na rodada seguinte |
| `registro.json` gravado entre a conferência e o apagar | a espera completa sai |
| clone em curso, vista de mais de 1 h | A1 |
| completa, vista de 8 dias, primeiro erro de sistema | A2 |
| completa, vista de 8 dias, sem erro | promove |

- **Instalação longa:** não conta no prazo. A espera nasce depois da instalação; o que corre dentro dela é o clone por blocos e o manifesto, e a idade só começa na primeira rodada que a vê. Para passar de 1 h com escritor vivo é preciso máquina suspensa no meio, salto de relógio ou clone muito lento.
- **Relógio errado:** aceito como limite. Não há relógio melhor que sobreviva a reinício, e a espera apagada por inteiro custa só refazer a instalação.
- **A1 é diferente:** ali não se perde cache, ganha-se um modelo errado. O critério de reversão do PR ("a perda custa refazer a instalação") não cobre esse caso. Na corrida real de `para_espera` com o `deps --selar` (árvore de 4926 entradas, 24 rodadas, vista envelhecida à mão, `cp` sem reflink), o `rmtree` parou em "Directory not empty" em todas; em 11 a espera se completou, e em 4 o modelo promovido tinha entradas a menos que a origem (1, 1 e 10 nas três cuja contagem guardei). A conferência não vê o furo porque o manifesto é feito do clone já furado.
- **Sugestão para A1 (não testada):** renomear a espera antes de apagar. O `lstat` que `para_espera` já faz (`:627`) e o `manifesto` pelo caminho (`:630`) passam a falhar, e a espera nunca se completa. O nome novo precisa de destino na limpeza, para a morte no meio não deixar sobra eterna.

## Conferência
- **Vista:** criada com `O_EXCL`, sem seguir link, na pasta das âncoras; não é renovada pela rodada seguinte; sai com a promovida e a apagada, e fica se a espera não saiu. Vista ilegível: a espera fica, com aviso.
- **`--seco`:** não cria, não tira e não lê a pasta corrente.
- **Testes:** `EsperaVencida`, `LimpaEspera` e `PorProjeto`, 34 testes, OK aqui. Há mutante para cada guarda nova, e as três specs do diff estão verdes no CI.

`gh pr checks 1685` no head revisado: tudo verde, só `bateria (espera parecer)` pendente, à espera do parecer.

- ci: 9f40ad6664c98d947d9651cfba55b615ab5c87b7 verde
