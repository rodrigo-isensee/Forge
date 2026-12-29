---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-teste-partida-lenta
commit: ec01c03973f28d9daa5ffffc85a16ce919290929
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, teste da partida lenta (E900.689, PR 1945)

## Parecer
Aprovado, sem achados. O diff muda só `tests/test_hooks.py` e o fragmento do changelog; `hooks/` fica igual. A corrida que deixou a `develop` vermelha sai, e o teste continua pegando o defeito que guarda. Esta segunda parte vem da conta e da medição do autor: não consegui rodar o mutante aqui (ver "O que não verifiquei").

- ci: ec01c03973f28d9daa5ffffc85a16ce919290929 verde

afrouxamento real: não. Nenhum controle fica mais fraco: o hook não muda, e o teste exige a mesma recusa, a mesma mensagem e o mesmo corte de 10 s. A folga para pegar o defeito diminui cerca de 1 s, mas continua acima de zero em qualquer carga (conta abaixo).

## A conta dos dois lados
O prazo conta da partida do processo, e o `sleep` antes do `exec` entra nessa idade. `p` é o tempo de partida do Python com os imports.

**Hook certo, folga para estender o prazo.** O alarme inicial é de 3 s.
- Antes: 3 s de atraso mais `p` já passavam dos 3 s. O alarme nascia com 1 ms (`max(..., 0.001)`) e disputava com a extensão para 7,5 s.
- Agora: sobra 1 s menos `p`. O autor mediu `p` de até 0,3 s, então restam uns 0,7 s.
- Com carga por núcleo de 2,5 ou mais, é o ajuste pela carga que leva o prazo a 7,5 s, antes da extensão do merge. Ele também roda depois de armar o alarme, então a folga é a mesma, e a mensagem também.

**Hook certo, o `git` lento.** Cada chamada dorme 3 s, 2 s abaixo do prazo próprio do `git` (5 s). A primeira termina por volta de 5 s e a segunda passaria de 8 s, então é o prazo de 7,5 s que vence, e não um erro interno.

**Hook certo, folga até o corte.** São 7,5 s mais 0,5 s do registro, que o `git` lento sempre esgota: 8 s. Medi 8,022 s no teste inteiro, com 2 s de folga até o corte.

**Hook com o defeito (prazo contado depois dos imports).** São 2 + `p` + 7,5 + 0,5 = 10 s mais `p`, e o corte de 10 s o mata. O `sleep` não encurta e a carga só aumenta `p`, então a folga é pequena mas nunca negativa. Antes ela era de 1 s mais `p`.

## A mensagem conferida
O teste segue exigindo o código 2 e o começo `R-REVIEW: o hook não decidiu em 7\.5 s `. A linha não foi tocada. A recusa pelo prazo inicial ou por erro interno continua reprovando o teste.

## O que rodei
- `python3 -m unittest -v --durations 0 tests.test_hooks.PrazoVencidoNaSessaoDoForge`: 11 testes, OK, em 29,3 s, com carga de 18,5 em 4 núcleos.
- `gh pr checks 1945` no head: tudo verde, fora `bateria (espera parecer)`, que aguarda os pareceres.

## O que não verifiquei
- O mutante declarado que reproduz o defeito (`tests/mutantes/v0481-prazo-forge-3.json`, a guarda da partida do processo em `hooks/_comum.py`): o `forge-mutante` recusou duas vezes, por CPU estrangulada na máquina, e não insisti. O job de mutação do CI também não o rodou ("sem spec de mutação no diff: nada a provar"). A prova de execução é a do autor, no corpo do PR: o teste caiu 28 de 28 vezes com o defeito, sem e com carga extra.
- A frequência de queda: rodei o teste uma vez só. As 90 execuções sem queda são do autor.
- A partida do Python perto de 1 s ou mais, que faria o teste cair de novo. O PR declara esse limite e o critério de reversão.
