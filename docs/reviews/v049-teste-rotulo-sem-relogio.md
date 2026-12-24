---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-rotulo-sem-relogio
commit: 44ec6c5d45cc12366951997a53eb6bd56410bfaf
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049, PR 1703 (a parada pelo rótulo se prova por contagem de leituras), E1.3691

## Achados
- A1 (recomendado) changelog.d/v049-teste-rotulo-sem-relogio.md:2 · o fragmento diz que o teste "segue acusando a parada que só vem depois da espera", mas a que dorme o prazo sem reler passa (reproduzido: rc=0). A perda só está no corpo do PR. Sugestão: "a parada que só vem depois de reler os checks".

## Parecer
Aprovado. 1.ª rodada, instância diferente do autor; diff `66bf0d27..44ec6c5d`: 1 commit, 3 arquivos (teste, spec de mutantes, fragmento). O `bin/forge-fechar` não muda.

- ci: 44ec6c5d45cc12366951997a53eb6bd56410bfaf verde

O `gh pr checks 1703` no head: suíte 1/10 a 10/10, instalação, mutação (specs do diff), catraca, catraca (conferência) e as partes da bateria em pass; só `bateria (espera parecer)` pendente, que espera os pareceres. O log do job de mutação não foi lido (só o resultado, pass).

**A contagem prova a parada pelo rótulo?** Sim, junto do código 6 e da linha `esperando rótulo <head>`, que seguem conferidos. No passo 4 (`bin/forge-fechar:2947`) e no P6 (`bin/forge-fechar:1389`) a parada fica dentro do laço, logo depois da leitura dos checks, e o `dormir` do laço é sempre seguido de outra leitura. Uma leitura só até o código 6 quer dizer que o laço não deu volta. O filtro do P6 prende a contagem ao sha da marca, e a do passo 4 ao `gh pr checks`; a contagem é lida antes da segunda chamada, então a retomada não a suja.

**A perda declarada é aceita?** Sim. Reproduzi: com um sono de 6 s em `esperando_rotulo`, antes da saída e sem reler, os dois testes seguem verdes; o limite de 5 s pegaria. O caso exige um sono novo fora do laço, que o script não tem, e o efeito seria só demora: a saída, o código e a ausência de merge não mudam. O limite por relógio, em troca, caía com a parada funcionando, segundo o corpo do PR (6,2 e 6,5 s; não reproduzi essas quedas).

**Há afrouxamento real?** Não. Sai uma detecção de demora do teste; nenhuma regra, trava ou invariante muda, o `tests/config.json` não é tocado e nenhum caso de merge indevido deixa de ser pego.

Testes e mutantes (só o que o diff toca):
- `python3 -m unittest tests.test_fechar_espera_rotulo_para`: 6 testes, OK (48,8 s).
- Os quatro mutantes de `tests/mutantes/v049-teste-rotulo-sem-relogio.json`, aplicados um por vez numa cópia de rascunho, cada um com o seu teste: os quatro morrem. Sem a parada, nos dois passos, pelo código (1 no lugar de 6). Com a parada só depois do prazo, no P6 pela contagem (7 no lugar de 1) e no passo 4, nesta execução, pelo código (1 no lugar de 6).
- O corpo do PR diz que o do passo 4 morre pela contagem. As duas mortes são possíveis: o prazo pode vencer entre a condição do mutante e a do fim da espera, na mesma volta. Nos dois casos o teste acusa, então não é achado.

O teste não mede mais tempo (nenhum `time.monotonic` nem `assertLess` no arquivo), os nomes dizem o que fazem e o tamanho cabe no teto (H1).
