---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-ci-sem-teste-repetido
commit: 492ff411752b3061b42b15e591baacd6240a0b1e
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, E900.1164 (PR 2015)

## Achados
- A1 (bloqueante) .github/workflows/ci.yml:307 · reproduzido (S1): a busca pula o head vizinho e aceita o verde de um mais antigo. Com a suíte do envio anterior VERMELHA no mesmo código e na mesma develop, `provada=true`; na base, `provada=false`. O PR promete que vermelho roda a suíte
- A2 (bloqueante) .github/workflows/ci.yml:299 · reproduzido (S2 e S3): compara a árvore dos heads, não a do merge de teste. Com um `merge -s ours` da develop no meio, o código testado muda e o diff só mostra parecer: código nunca testado, ou já vermelho, passa como testado

## Sondas
- S1 · código verde, parecer 1 com a parte 3 em failure, parecer 2 enviado, mesma develop · espera: provada=false · obtido: provada=true pelo run do código (na base 5aaf8f115: false)
- S2 · código verde, `merge -s ours` da develop com a parte 3 em failure, parecer enviado · espera: provada=false · obtido: provada=true, com lib.py 1 no merge testado e 0 no atual (na base 5aaf8f115: false)
- S3 · código verde, `merge -s ours` da develop e parecer no mesmo envio · espera: provada=false · obtido: provada=true, com lib.py 1 no merge testado e 0 no atual (na base 5aaf8f115: true, defeito anterior ao PR)

## Parecer
Reprovado, por dois casos reproduzidos com o passo `arvore` extraído do `ci.yml`, git real e `gh` falso com um run por head. O desenho é bom e a correção é pequena.

**Há caso em que código não testado passa como testado?** Sim, o A2. O reaproveitamento compara a árvore de dois heads do PR, mas a suíte testa o merge de cada head com a develop. Se a base comum entre a branch e a develop muda no meio, dois heads de árvore igual dão merges diferentes. O gatilho é raro (`merge -s ours`, ou merge desfeito no mesmo envio), mas o efeito é grave: a rodada ainda sela a árvore como testada, e o push na develop pode pular a suíte pelo mesmo selo. A S3 já existia na base; a S2 é nova, porque a busca em até 10 heads passa por cima do head do merge, cuja suíte estava vermelha.

**Correção sugerida para o A2 (não testada aqui):** exigir que o `git merge-base --all` da develop testada com o head candidato seja igual ao dela com o head atual. Mesma develop, mesma base comum e heads que só diferem em parecer dão o mesmo código no merge. Outra saída é comparar a árvore do merge que cada rodada selou.

**Correção sugerida para o A1:** se algum head entre o do código e o atual tem parte da suíte ou teto em `failure` sobre a mesma develop, a suíte roda. As duas correções pedem teste do ramo de falha e mutante declarado.

**O que está certo:**
- As 10 partes e o teto são exigidos por nome, sem repetição; parte pulada, cancelada ou sem fim não conta.
- O estado é lido antes dos jobs, então rodada concluída é julgada pelos jobs finais. Resposta ilegível e prazo vencido rodam a suíte.
- A develop comparada passa a ser o primeiro pai do merge de teste, a mesma que a rodada gravou. Isso fecha o furo da develop do evento e não abriu outro nas sondas.
- A espera de 20 min cabe nos 25 do job; se o job estourar, as partes são puladas e o agregador reprova.

**O que o autor diz que afrouxa:** incompleto. Além da rodada aberta com a suíte verde, afrouxa a busca atrás do envio anterior, que hoje ignora o vermelho dele (A1). O texto do PR precisa dizer isso, ou deixar de ser verdade com a correção.

**O pedido do dono:** resolve a maior parte no Forge, depois das correções. A suíte inteira deixa de repetir no envio só de parecer; pela simulação do autor, que não refiz, em 62 de 73 casos. A junção na develop já pulava com o conteúdo igual e segue assim. Continuam repetindo no envio de parecer a instalação, a mutação das specs do diff e, enquanto o `bateria` anterior não está verde, os passos de lint e o shellcheck. O modelo dos projetos fica para o PR próprio e não bloqueia.

afrouxamento real: sim. Rodada ainda aberta passa a valer com a suíte toda verde, o que é aceitável; e o vermelho do envio anterior deixa de forçar a suíte, o que não é (A1).

Prova: `tests.test_ci_workflow`, 83 testes, OK. O CI do head está verde, mutação das três specs inclusa; os testes dele não cobrem os casos S1 a S3.

- ci: 492ff411752b3061b42b15e591baacd6240a0b1e verde
