---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-git-neutro
commit: 8c0eb0ad9fdbcb2ff6c6500e7219c09d286aa31b
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049-fechar-git-neutro (E1.3893, PR 1721)

Diff da base ao head `8c0eb0ad`: `bin/forge-fechar`, o mapa do `bin/forge-testes`, testes, specs de mutação e fragmento do changelog. Sem workflow, dependência nem segredo.

## Gatilhos
Gatilhos: controle do Forge que decide o envio (pasta de ganchos, destino e rede da cópia).

## Achados
- A1 (bloqueante) bin/forge-fechar:171 · a conferência de ganchos lê só a pasta; no git 2.55 em diante a config da cópia tem outros ajustes de gancho, que nem ela nem a lista da linha 162 cobrem. O envio segue onde devia recusar (R-VERIFY). Recusar todo ajuste de gancho vindo da cópia.
- A2 (recomendado) bin/forge-fechar:165 · a config da cópia ainda pode acrescentar uma tag ao que o envio leva ao repositório certo. Fixar o envio só nas referências pedidas pelo script.
- A3 (recomendado) changelog.d/v049-fechar-git-neutro.md:2 · o aviso de usar só pasta de confiança está no corpo do PR e no commit, não no changelog nem no cabeçalho do script. Repetir nos dois.

## Sondas
- S1 · cópia com a pasta de ganchos do projeto e um ajuste de gancho do git novo na config local; push e commit pela função do script · espera: recusa, rc=128 · obtido: rc=0, o git é chamado e o ajuste chega sem troca

## Detalhe dos achados
- **A1:** severidade média, esforço P, dono: autor do PR. A sonda prova o lado do script, em git 2.53.0; o efeito no git novo vem da leitura do código e da documentação públicos do git 2.55 e 2.56, não de execução aqui. Correção mínima: em `conferir_envio`, recusar qualquer chave da seção de ganchos em escopo da cópia (local ou worktree), como `conferir_rede` já faz com a rede; a do usuário segue valendo. Com teste e mutante.
- **A2:** severidade baixa, esforço P, dono: autor do PR. Reproduzido em repositório descartável, com git 2.53.0.
- **A3:** informativo, esforço P, dono: autor do PR.

## O que foi conferido
- **Destino do envio:** o grupo de remotos aceito pelo `push` desde o git 2.55 é recusado (`bin/forge-fechar:165`, sondado: rc 128 antes de o git rodar). Também recusados: endereço de envio próprio, reescrita de endereço, proxy e config que não se lê. Remoto padrão e refspec da config não mudam o destino, porque o script sempre nomeia o `origin` e as duas pontas; espelho e transporte por programa fazem o git falhar sem enviar (sondados). Não achei outra chave que troque o repositório de destino.
- **Pasta de ganchos:** valor fora do projeto é recusado em qualquer escopo da cópia, com include e config de worktree (testes de `EnvioConferido`).
- **Texto:** o corpo do PR e a mensagem do commit `99e55e36` trazem o aviso de usar uma pasta de confiança. O fragmento do changelog diz que os ganchos e a config do usuário seguem valendo: com o A1 aberto, isso promete mais do que o código faz no git novo.
- **Afrouxamento real: não.** Em relação à base, só entram recusas e neutralizações; nenhum portão, check ou gancho sai.

## Riscos aceitos e ferramentas
O dono aceitou em 24/12 o risco que resta no `forge-fechar`, com o aviso de usá-lo só em pasta de confiança (`docs/pedidos/v049.md`). O A1 não entra nesse aceite: o texto aceito fala das verificações que estão na pasta, e ali elas deixam de rodar sem aviso.

Suíte: CI do head todo verde, mutação inclusa, fora a `bateria`, que espera o parecer. Rodei aqui as classes `ProgramaDaCopia` e `EnvioConferido`: 30 testes OK.
- ci: 8c0eb0ad9fdbcb2ff6c6500e7219c09d286aa31b verde

Ferramentas: leitura estática, sondas em repositório descartável sem rede e unittest local. Lacuna: não há git 2.55 ou mais novo nesta máquina.
