---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-piso-do-forge
commit: 085ad8e109d003485e4dadd122caa503611eec17
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, E900.126 (PR 1747)

Aprovado, com uma recomendação. No clone do Forge íntegro, o vigia deixa de dizer verde sem os três checks do piso, também com as regras do destino vazias. O código carregado é o do próprio vigia, nunca o da cópia vigiada. Resta um caso de dúvida que ainda cai no comportamento antigo: o manifesto presente que não se lê (A1).

Gatilhos: CI/CD (leitura do resultado dos checks exigidos; `bin/forge-vigiar-ci`).

- ci: 085ad8e109d003485e4dadd122caa503611eec17 verde

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:166 · Manifesto presente e ilegível (JSON quebrado, vazio) vale como "não é o Forge": sem piso e, com as regras do destino vazias, `fim=verde` (reproduzido). Na dúvida deve sair `fim=erro`, como já sai com o git sem resposta. Falta o teste do caso.

## Sondas

## Detalhe dos achados
**A1, severidade baixa.** Evidência: `e_o_forge` devolve falso tanto para "outro nome" quanto para "não consegui ler" (`bin/forge-check:13758`), e o vigia não distingue os dois (`bin/forge-vigiar-ci:166`). O caso natural é um conflito de versão ainda aberto no manifesto. Só aparece com duas falhas juntas: manifesto ilegível e regras do destino vazias. O ruleset da develop, lido hoje, traz os três checks. O comportamento é o mesmo da develop: não é regressão, e o vigia só avisa, não mescla.
Correção mínima: em `piso_da_copia`, ler o manifesto antes e devolver `None` se ele existe e não é um objeto JSON com `name` em texto; um teste e um mutante para o caso. A mensagem de `fim=erro` (`bin/forge-vigiar-ci:262`) hoje só fala do git e precisa cobrir os dois motivos. Esforço P. Dono: o autor do PR.

## Respostas às perguntas
Casos medidos com repositórios descartáveis, chamando a função do vigia de dentro de cada um; os marcados com (fim) também de ponta a ponta, com o `gh` falso dos testes.

| Caso | Resultado |
|---|---|
| clone íntegro (fim), subpasta, subpasta por link, dentro da pasta do git | piso exigido |
| worktree | piso exigido |
| `origin` diferente | piso exigido: a decisão não olha o `origin` |
| cache do doutor vazio | piso exigido |
| manifesto ausente (fim), também em worktree | sem piso: por definição, não é o Forge |
| manifesto ilegível (fim) | sem piso: A1 |
| marca de projeto ou prova do doutor na cópia | sem piso: é projeto, a mesma regra do `forge-check` |

1. **Ainda há verde sem o piso?** Só no manifesto ausente ou ilegível. O ausente é a definição de "não é o Forge" e fica como está; o ilegível é A1.
2. **De onde vem o `forge-check`?** Da pasta do próprio vigia, com o caminho resolvido (`bin/forge-vigiar-ci:150-155`). Num plugin de terceiro com `bin/forge-check` e módulos próprios de mesmo nome, nada dele foi executado: da cópia vigiada só se lê o manifesto, como dado, e o git roda com o ambiente neutro do `forge-check`.
3. **Na dúvida, erra para que lado?** Git ausente, sem resposta ou `forge-check` ausente: `fim=erro` (2), nunca verde (`bin/forge-vigiar-ci:167`). Exceção: A1.
4. **Projeto sem relação com o Forge:** igual. Sem manifesto de plugin, o `forge-check` nem é carregado (`bin/forge-vigiar-ci:163`). O projeto que é plugin de outro nome segue sem piso; a única diferença é sair `fim=erro` se o git não responde, declarada no PR.

## Há afrouxamento real de controle?
**Afrouxamento real: não.** Comparado com a develop, o piso só soma aos exigidos (`bin/forge-vigiar-ci:265`). Nenhum check deixa de ser exigido, nenhuma recusa saiu, nenhuma asserção de teste foi retirada.

## CI e testes
No commit revisado, as 10 partes da suíte, o teto de pulados, a instalação e a catraca terminaram verdes. A mutação da spec deste PR, com 8 mutantes, também: é a prova que o autor não rodou na máquina dele. Os 6 testes do piso passam também aqui. A igualdade entre a lista do vigia e a do `forge-check` tem teste próprio.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais em repositórios descartáveis e os testes novos. Suíte e mutação só no CI.
