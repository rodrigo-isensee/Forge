---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-ci-sem-teste-repetido
commit: 492ff411752b3061b42b15e591baacd6240a0b1e
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1166 (PR 2015)

Reprovado, com um bloqueante. A troca da base comparada está certa e fecha uma falha que já existia. A procura por rodadas mais antigas, porém, aceita um verde que não vale para o conteúdo atual do merge de teste, num caso em que a versão da develop roda a suíte.

Gatilhos: CI/CD (`.github/workflows/ci.yml`, `scripts/ci-reaproveita.py`).

- ci: 492ff411752b3061b42b15e591baacd6240a0b1e verde

## Achados
- A1 (bloqueante) .github/workflows/ci.yml:299 · a conferência de "só parecer" compara os heads, não o conteúdo do merge de teste; com a procura em até 10 commits (linha 307), um verde antigo vale sobre uma rodada mais nova vermelha de conteúdo diferente do testado. Reproduzido (S1)
- A2 (recomendado) .github/workflows/ci.yml:313 · a rodada mais antiga decide primeiro, e o vermelho de uma rodada mais nova entre as candidatas não é consultado; o PR diz que com vermelho a suíte roda

## Sondas
- S1 · passo `arvore` com API simulada: rodada antiga verde, rodada do envio anterior vermelha, mesma base, merge de teste com código diferente do testado, envio novo só de parecer · espera: provada=false · obtido: provada=true (na develop: provada=false)

## Detalhe dos achados
**A1.** Severidade média; esforço P; dono: `devops-engineer`. Exige escrita numa branch do próprio repositório, e o code review segue como barreira; por isso não é alta. O efeito é o check exigido ficar verde sem a suíte ter rodado sobre aquele código, e o selo da árvore (`.github/workflows/ci.yml:340`) faz a junção na develop também não a rodar.

Origem: comparar só os heads já era assim na develop, onde a mesma lacuna existe quando a rodada imediatamente anterior é a verde. O que é novo neste PR é passar por cima da rodada vermelha mais recente.

Correção mínima: em `so_parecer`, comparar o merge de teste do head candidato sobre `BASE_SHA` com o merge de teste atual (`HEAD`), e não os dois heads. Assim, qualquer diferença de código no conteúdo testado roda a suíte, e as duas formas da lacuna fecham. Erro ou conflito nesse cálculo deixa `provada=false`. Teste novo: a S1, e a variante em que a rodada anterior é a verde.

**A2.** Severidade baixa; esforço P; dono: `devops-engineer`. Mesmo com A1 corrigido, o vermelho mais recente do mesmo conteúdo ficaria ignorado. Correção: rodada candidata mais nova com parte em falha desliga o reaproveitamento; ou o texto do PR e o comentário do passo passam a dizer que o verde mais antigo prevalece.

## Respostas às perguntas
1. **Um envio com código passa por envio só de parecer?** No envio comum, não: arquivo de código, modelo, ameaças, aceite, nome citado em teste, lista vazia ou erro do git param a busca. Há a exceção do A1.
2. **Permissões do token:** iguais. Nenhum bloco `permissions:` mudou; o job `arvore` segue com leitura de conteúdo e de execuções, e o token fica só no passo que consulta a API.
3. **Nome do check exigido:** igual. O agregador (`.github/workflows/ci.yml:905`) não foi tocado.
4. **Dado do PR em comando:** sem interpolação nova em `run:`. Os valores entram por `env:` e são usados entre aspas; os commits vêm do git, o número da rodada é conferido como só dígitos, e a base é o identificador calculado no próprio checkout.
5. **A falha que já existia:** confirmada. Na develop, a base gravada e a comparada vêm do evento, que pode estar atrás da ponta de fato testada; assim, duas rodadas sobre pontas diferentes podiam parecer iguais. Agora as duas vêm do primeiro pai do merge de teste (`.github/workflows/ci.yml:270`). Artefato antigo, com a base do evento, não cria acerto falso: ela nunca é mais nova que a ponta testada.
6. **Rodada ainda aberta:** aceitável. Só vale com as 10 partes e o teto já verdes, e os demais jobs exigidos rodam ou são conferidos no envio novo. A espera tem prazo, e o fim dele roda a suíte.

## Há afrouxamento real de controle?
**afrouxamento real: sim.** Rodada ainda aberta e rodadas mais antigas passam a servir de prova, e hoje isso inclui o caso do A1. Corrigido o A1, resta a rodada aberta com a suíte já verde e o alcance maior da busca; o rótulo segue necessário. A base comparada fica mais rígida.

## Provas
- Passo `arvore` das duas versões executado num repositório descartável, com a API simulada: S1, e a variante com a rodada anterior verde (`provada=true` nas duas versões).
- Merge de teste do PR: o primeiro pai é igual à base do artefato gravado pela rodada do commit revisado.
- `tests.test_ci_workflow`: 83 testes, `OK`, na cópia de revisão.
- Suíte e mutação das três specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas acima e os testes do diff. A espera por rodada aberta não foi vista no serviço real.
