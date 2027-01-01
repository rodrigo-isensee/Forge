---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-exigidos-ilegiveis
commit: b0e22736d4140699ca39194560a3ceb809e20324
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052 (E900.1612), leitura dos checks exigidos que falha, ajuda do código 6 e parada pela trava (PR 2075)

Lido: o diff inteiro contra a base `d30ecbb7f213d1448442d1803523fe36f4d0e9de`, 4 commits e 9 arquivos; no `bin/forge-fechar`, também `o_que_houve`, `fim`, `dormir`, `ler`, `exigidos_ok`, o P6 da promoção, o passo 6 e as chamadas de `esperando_rotulo`.

## Achados anteriores
Rodada 1, head `074de751c5dfebdfb17ed4d1b50452e2cb64c0fa`; os dois estão fechados, ver a revalidação abaixo.

- A1 (recomendado) bin/forge-fechar:1019 · limite de uso em 403 com outro texto (`RATE LIMIT`, `abuse detection mechanism`) cai na falta de permissão: segue com aviso que culpa a credencial. Compare sem caixa, inclua esse texto e ponha no aviso a causa lida, já filtrada, no lugar de "403 ou 404"
- A2 (recomendado) bin/forge-fechar:1038 · a leitura do ruleset não pede `per_page`, e a API devolve 30 regras por página: a partir da 31.ª, o check exigido some calado. Já era assim antes do PR; a leitura da linha 3311 pede 100 e recusa página cheia. Não reproduzido

## Sondas anteriores
- S1 · proteção clássica com 404 `branch not protected`, `Branch is not protected` e `Branch not protected.` · espera: nunca calado · obtido: os três seguem com aviso, 1 leitura
- S2 · 404 `branch not found` em minúsculas · espera: nunca calado · obtido: segue com aviso
- S3 · `HTTP 404` e `HTTP 403` sem parênteses, 429, 503 e `Branch not protected (HTTP 500)` · espera: para · obtido: código 1, 3 leituras, nenhuma junção, nenhuma trava no disco
- S4 · 403 com `RATE LIMIT exceeded` e com `abuse detection mechanism` · espera: para, como o limite de uso · obtido: segue com aviso de permissão, 1 leitura, 1 junção (A1)
- S5 · corpos `{"contexts":null}`, `[]` na proteção, `null` no ruleset e regra com `parameters` vazio · espera: para · obtido: código 1, 3 leituras, nenhuma junção
- S6 · `gh` 2.106.0 real contra servidor local: corpo vazio com 200, HTML com 200, 404 e 502, JSON `{}` com 502 · espera: falha sem o código entre parênteses · obtido: isso nos cinco, logo o script para
- S7 · `gh` real contra servidor local: 401, 403, 403 de limite e 429 em JSON · espera: a linha `gh: <mensagem> (HTTP <n>)` que os testes usam · obtido: a mesma forma
- S8 · os dois filtros do script no `gh` real, na develop e na homolog · espera: 3 checks no ruleset e `Branch not protected (HTTP 404)` na proteção · obtido: isso nas duas
- S9 · os testes novos com o `bin/forge-fechar` da base · espera: falham · obtido: 23 falhas, contando os subcasos
- S10 · `bin/forge-fechar` sem `LC_ALL=C` e sem `-a` no filtro da recusa · espera: caem os casos do NUL e do byte inválido · obtido: caem os dois
- S11 · `tests.test_plano_roda_o_teste_certo` e `tests.test_testes_plano_barato` na junção simulada com a develop `144034f4f` · espera: passam · obtido: 17 testes, OK

## Parecer anterior
**Aprovado**, com duas recomendações que não seguram o merge.

afrouxamento real: não. Nenhuma parada some nem muda de código. Onde antes seguia calado, agora para ou avisa; só a branch sem proteção continua sem aviso.

- ci: 074de751c5dfebdfb17ed4d1b50452e2cb64c0fa verde

### A separação dos casos
- **Calado:** só o texto exato `Branch not protected (HTTP 404)`. Qualquer variação vira aviso ou parada (S1 e S3).
- **Aviso:** exige 403 ou 404 entre parênteses na linha do `gh`. O que não tem essa forma para.
- **Ponto fraco:** dentro do 403 e do 404, `Branch not found` e o limite de uso se reconhecem pelo texto. Se o texto mudar, a parada vira aviso, nunca silêncio (S2 e S4). É menos do que o PR promete para o limite de uso, e mais do que a base fazia: A1.
- **O aviso é claro** no efeito: diz qual leitura faltou, o que deixa de ser cobrado e o que segue valendo. A causa fica genérica ("403 ou 404"), e A1 pede a causa lida.

### Piso, repetição e trava
- **Piso:** `exigidos` nasce de `CHECKS_EXIGIDOS`, que é só leitura, e a função apenas acrescenta. O passo 6 e o P6 ainda cobram todo check-run do head.
- **Tempo:** no caso comum são as mesmas 2 chamadas de antes, sem pausa. Cada uma repete no máximo 2 vezes, com a pausa de `FORGE_FECHAR_PAUSA` (3 s por padrão, 30 s no teto), como em `ler`: no pior caso, 4 pausas somadas.
- **Trava:** a função roda no processo principal, e o `die` passa pelo `fim`, que solta a trava (S3).
- **Fechamento e promoção:** a mesma função, com o destino em `alvo`; muda só o nome do passo na parada. Os dois caminhos têm teste de parada e de aviso.

### Os dois pontos pequenos
- **Código 6:** a ajuda diz o que o código faz. No passo 4, a saída 6 depende de `--esperar-rotulo`; no passo 6 e no P6, não.
- **Trava trocada:** a frase nasce vazia e só é preenchida depois do `gh pr ready`. O teste cobre o PR que era rascunho e o que não era.

### Testes antigos que mudaram
- **Filtro do ruleset:** a asserção segue exigindo a chamada inteira, agora com o filtro novo. Não perdeu força.
- **`gh` falso:** em `tests/test_fechar.py`, a branch sem regra responde vazio com sucesso, como o GitHub; antes falhava. Em `tests/test_forge_fechar.py`, a falha ganhou a linha de erro real, e o corpo do erro continua saindo, que é o que o teste precisa.
- **Os dois mutantes de `tests/mutantes/v0474-merge-checks-2.json`:** provam o mesmo, que a saída de uma leitura que falha não vira check exigido. O primeiro cobre o ramo do aviso e mantém o teste. O segundo cobre o ramo calado e passou a um teste que exercita esse ramo.

### Junção com a develop
Os PRs 2072 e 2070 entraram depois da base. Nenhum arquivo em comum, junção sem conflito, e o teste do plano passa nela (S11).

### CI
24 checks verdes no head: as 10 partes da suíte, a instalação, a catraca, as 3 specs de mutação e os demais. Pendente só `bateria (suíte verde, falta parecer)`, que espera este parecer.

# Revalidação: head b0e22736d (rodada 2)

Delta lido: `forge-check parecer delta`, de `074de751c5dfebdfb17ed4d1b50452e2cb64c0fa` até `b0e22736d4140699ca39194560a3ceb809e20324`: 2 commits e 9 arquivos, 30 linhas novas e 14 removidas em `bin/forge-fechar`.

## Achados
- A3 (recomendado) bin/forge-fechar:1037 · corpo `{}` ou `null` na proteção clássica para certo, mas o próximo passo manda conferir rede e credencial, e a falha é da resposta. O filtro dela não confere a forma antes de `.contexts[]`, como o do ruleset faz; conferir ali leva ao passo certo

## Sondas
- S12 · os testes do delta com o `bin/forge-fechar` do head anterior · espera: reprovam · obtido: 47 falhas, contando os subcasos, boa parte só pela frase ou pelo endereço novo; com o script do head, OK
- S13 · proteção clássica, 404 com `branch not protected` e com `Not Found.` · espera: para · obtido: 3 leituras, código 1, nenhuma junção
- S14 · proteção clássica, `RATE LIMIT exceeded (HTTP 403)` na 1.ª linha e `Not Found (HTTP 404)` na 2.ª · espera: para · obtido: 3 leituras, código 1, manda esperar o limite
- S15 · proteção clássica, `Not Found (HTTP 404)` e o pedido de escopo do `gh` na 2.ª linha · espera: aviso · obtido: aviso com a causa, 1 leitura, 1 junção
- S16 · ruleset com 151 regras · espera: para · obtido: 3 leituras, código 1, causa `100 regras ou mais`
- S17 · ruleset com 99 regras, o check exigido na última · espera: o check é cobrado · obtido: 1 leitura, código 1, nenhuma junção
- S18 · proteção clássica com corpo `{}` e com `null` · espera: para e manda conferir a resposta · obtido: para, mas manda conferir rede e credencial (A3)
- S19 · 403 com texto de recurso do plano pago, em cada leitura · espera: para, como o PR declara · obtido: 3 leituras, código 1, nenhuma junção
- S20 · o filtro novo do ruleset no `gh` real, na develop e na homolog · espera: os 3 checks · obtido: isso nas duas; a proteção clássica responde `Branch not protected (HTTP 404)`

## Parecer
**Aprovado**, com uma recomendação que não segura o merge.

afrouxamento real: não. Nenhuma resposta que parava passa a seguir. Param a mais o ruleset sem permissão, a página cheia e o 403 ou 404 de texto desconhecido. Some um aviso só, no 404 `Required status checks not enabled`: o caso já seguia, e o texto diz que não há check exigido ali.

- ci: b0e22736d4140699ca39194560a3ceb809e20324 verde

### Achados da rodada 1
- **A1, fechado:** só quatro respostas inteiras de falta de permissão seguem com aviso, e só na proteção clássica. O limite de uso para em qualquer texto e caixa, e o aviso traz a causa lida.
- **A2, fechado:** a leitura do ruleset pede 100 regras e para com 100 ou mais (S16 e S17). Os mutantes LX-M34, LX-M35 e LX-M36 guardam os dois lados do limite e o tamanho pedido.

### O teste do ruleset ilegível
A mudança só aperta: com o ruleset ilegível e a proteção lida e verde, antes o teste esperava a junção; agora espera código 1, a causa e nenhuma junção. O que o valor antigo provava segue guardado: o check da proteção clássica é cobrado em `test_exigido_da_protecao_em_skipping_para`, e a saída de leitura que falha não vira exigido nos mutantes M15 e M16 da spec antiga. O nome ficou de antes e já não descreve o valor esperado; o comentário do teste explica a mudança.

### Defeito novo
Nenhum que bloqueie. A releitura do PR na parada só escolhe a frase: se ela falha, a parada sai igual. O número do PR já está lido nos dois caminhos, fechamento e promoção. No `gh` falso de `tests/test_fechar.py`, a condição nova separa pelo filtro as duas leituras de mesmo endereço, e a do fechamento passou a exigir o tamanho da página.

### Testes, junção e CI
- **Testes do diff:** 38, verdes no head (`test_fechar_exigidos_ilegiveis`, `test_fechar_recusa_legivel` e `FecharExigidosDoDestino`). `shellcheck` do script sem achado. `tests/test_fechar.py` ficou só no CI.
- **Junção simulada com a develop `7835ebbd6`:** sem conflito; `tests/test_fechar.py` mudou dos dois lados, em trechos distantes.
- **CI no head:** as 10 partes da suíte, a instalação, a catraca e as 4 specs de mutação do diff verdes; pendente só `bateria (espera parecer)`.
