---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-espera-amarela
commit: d0db1568e1c1005457dfa4ff4b5d9846574fd56e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (PR 1041, espera amarela pela B2, volta 5, E14.675)

Revalidação (H3, R-REVIEW). Li só o delta que `forge-check parecer delta docs/reviews/v048-espera-amarela.md` aponta, de 0567d10f até d0db1568: `.github/workflows/espera.yml` (:18 a :21), `tests/test_espera_amarela.py` (test_7b) e o mutante E9 em `tests/mutantes/v048-espera-amarela.json`.

Situação dos achados da rodada anterior:
- **A5 resolvido.** O grupo agora é `espera-<PR>-rotulo` para labeled, unlabeled e edited e `espera-<PR>-head` para opened, synchronize e reopened (espera.yml:21). Assim o push novo segue cancelando a espera velha do head, e o rótulo ou a edição só cancelam o run de rótulo anterior. A expressão é a que eu sugeri. O test_7b fixa o grupo, e o mutante E9, que tira o sufixo, morreu.
- Li a corrida que a separação abre: uma perna Catraca do head e outra do rótulo rodando no mesmo sha. A perna do head pega o run mais novo (`last` por created_at, :62). Por isso ela só grava `pending` sobre o run velho se o run do rótulo ainda não existir na leitura. Nesse caso o run do rótulo teria de nascer e terminar no segundo entre a leitura e o POST (:87). Não é um defeito provado, e não abro achado.
- **A2 fora desta branch**, como antes. O merge deste PR depende do PR próprio em `bin/forge-check`.
- **A4 continua recomendado** (palavra do dono sobre o check run verde ao lado do amarelo). Vira cartão.

## Achados
- A4 (recomendado) docs/protecao-de-branch.md:31 · O check run verde `catraca (espera rótulo)` (e `bateria (espera parecer)`) ao lado do status amarelo contraria o "nunca verde" da ordem do dono de 29/11 21:05; o limite está documentado, aceitá-lo cabe ao dono (R-DECISAO)

## Ferramentas citadas
- ci: d0db1568e1c1005457dfa4ff4b5d9846574fd56e verde
- suíte: d0db1568e1c1005457dfa4ff4b5d9846574fd56e rc=0 módulos=test_espera_amarela,test_textos_ci_custo
- runs do head: os runs CI 46342282668, Catraca 46342282697, Obsoletas 46342282684 e Espera 46342282742 saíram `completed success`. Suíte 1/5 a 5/5, passos, verificações longas, python 3.14, instalação, árvore e catraca (conferência) ficaram em pass. No head, os status `bateria (espera parecer)` (pending às 02:57:26Z, depois do agregador) e `catraca (espera rótulo)` (pending às 02:40:48Z) são o amarelo do desenho. Por eles o `gh pr checks 1041` sai 8 (ver A2).
- testes do arquivo mudado e o de custo: `python3 -m unittest tests.test_espera_amarela tests.test_textos_ci_custo` deu 22 testes OK.
- mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v048-espera-amarela.json` matou E1 a E9. `--cobertura --base 0567d10f30a5618e521bff5e313b927ad75f13b8` saiu 0.
- catraca local (`tests/catraca.py --base 09792e28a0000c994ecedd9788c933d5090367d3`) pede o rótulo `afrouxa-regra` do dono pela mudança em `.github/workflows/espera.yml` (R-CONFORMIDADE). O rótulo é do dono, e este parecer não o dispensa.

## Parecer
Aprovado no delta. O A5 está resolvido com fixação e mutante, e o CI do head está verde. O A4 vira cartão depois do merge. O merge depende de duas coisas: o PR do A2 e o rótulo do dono.

O commit é limpo, e o tamanho fica dentro do H1 (2 linhas de código).
