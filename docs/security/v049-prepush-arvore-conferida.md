---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-prepush-arvore-conferida
commit: 4341927770bbe3c0691046caf6de25ad71d0f552
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (E1.3849, PR 1723)

Afrouxamento real: não. Toda leitura que mudou ficou igual ou mais estrita: índice ilegível e `status` que falha, que antes passavam por árvore limpa, agora valem "não limpa"; o que o `status` deixou de olhar é recusado antes pelo `indice_simples`. Nenhum bloqueio sai do gancho.

O conserto vai na direção certa e cobre os casos que declara. Falta um caso para a frase da entrega ("só conta como limpa quando foi lida inteira") ser verdadeira, e a correção é pequena.

## Gatilhos
Gatilhos: gancho de envio (`.githooks/pre-push`, arquivo protegido)

## Achados
- A1 (bloqueante) .githooks/pre-push:282 · reproduzido: arquivo rastreado que o índice manda o git não reler passa por limpo; a prova verde é gravada para um commit cujo teste está quebrado. Contraria o requisito da entrega (linha 278). Correção: recusar no `indice_simples` toda entrada com marca, e testar as duas marcas.
- A2 (recomendado) .githooks/pre-push:303 · reproduzido: a lista de não rastreados é a única leitura da árvore neste trecho sem `-c core.fsmonitor=false`, e por ela o hook ainda segue a configuração da cópia. Correção: a mesma opção na linha 303 e um teste que rode o hook inteiro, não só as funções.

## Sondas
- S1 · commit com `tests/test_a.py` que falha, `git update-index --assume-unchanged` nele, versão boa no disco, envio com `FORGE_PREPUSH_SUITE=1` · espera: árvore não limpa, sem prova · obtido: rc 0 e a árvore do commit quebrado gravada em `.verde`
- S2 · `git update-index --skip-worktree bin/forge-sugerir`, arquivo mudado no disco, envio com a suíte inteira · espera: árvore não limpa, sem prova · obtido: `arvore_limpa` verdadeira e `.verde` gravada

## Detalhe dos achados
**Perguntas do brief.** Na dúvida, a árvore é tida como não limpa em todos os caminhos? Quase: os quatro usos (linhas 438, 457, 575 e 726) passam por `arvore_limpa`, que recusa índice ilegível, entrada que não é arquivo nem link e `status` que falha. Sobra prova verde gravada sem leitura inteira? Sim, no caso do A1.

**A1.** Severidade baixa; esforço P; dono: tech-lead. O comportamento já existia antes deste PR e não é regressão; bloqueia por ser o requisito que a entrega declara no título, no comentário da linha 278 e no fragmento do changelog. O efeito fica no envio local: a bateria do CI do PR roda sobre o commit e continua decidindo o merge. Correção mínima, conferida em cópia descartável: listar o índice com `ls-files -s -v` e só aceitar entradas de marca `H` que não sejam do modo 160000; a árvore comum continuou limpa e as duas marcas passaram a "não limpa".

**A2.** Severidade baixa; esforço P; dono: tech-lead. Com a opção acrescentada só nessa linha, em cópia descartável, o hook deixou de seguir a configuração nos três modos de envio. O teste atual não vê o caso porque roda só as duas funções.

**Conferido sem achado:** repositório interno no índice, fora do índice e não rastreado, nos três modos; nome de arquivo com quebra de linha; árvore que muda na espera e durante a suíte; a mudança em `bin/forge-testes` só acrescenta um módulo ao mapa.

**CI do head:** as duas specs de mutação, a instalação e as verificações longas estão verdes. A rodada vermelha da `catraca` foi substituída por outra mais nova no mesmo head; a mais nova está verde na conferência e só espera o rótulo, por mudança em arquivo protegido.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, teste novo rodado aqui (10 casos verdes), análise estática do shell sem aviso, sondas em repositório descartável. A varredura de segredos não está no PATH deste ambiente; a do CI cobre.
