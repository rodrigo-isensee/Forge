---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-vigia-git-neutro
commit: d42c2379e7d42af8d83351b94f10926c7060836c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049-vigia-git-neutro (PR 1726, E1.3834)

Gatilhos: controles do Forge (`hooks/vigia.py`)

Afrouxamento real: sim. O `vigia` avisa menos dentro de repositório aninhado registrado no índice (`R-CONFORMIDADE`). É o que o dono autorizou em 24/12/2026.

## Achados
- A1 (recomendado) changelog.d/v049-vigia-git-neutro.md:2 · não explorável: a lista do que fica sem aviso, igual no corpo do PR, não cita o commit novo num repositório aninhado dentro de outro, quando nenhum arquivo muda. Os arquivos dele seguem acusados.
- A2 (recomendado) docs/hooks.md:96 · não explorável: a seção "O que não detecta" do `vigia` ainda não cita as perdas deste PR; o próprio corpo do PR registra a pendência.

## Sondas

## Conferência
- **Nenhum bloqueio muda.** O código só toca `arquivos_em_vigor`, `hashes` e `violacoes_de_git`, que alimentam o aviso ao usuário (`hooks/vigia.py:500-558`). A única saída com `decision: block` vem de `aviso_time_parado` (`hooks/vigia.py:836-863`, `:890-891`), que não lê nenhuma das três e não mudou. Nenhum outro hook nem o validador as usa.
- **A leitura do git (`hooks/vigia.py:494`) não entra no repositório aninhado.** Conferido de ponta a ponta, em repositório de brinquedo: aninhado registrado, sem registro, com commit novo, com mudança no índice, com a pasta do git fora dele e com a configuração do projeto pedindo o contrário. Em nenhum caso o programa do aninhado rodou.
- **Fora do aninhado a leitura é a mesma.** Arquivo novo, alterado, com permissão mudada e link dão saída idêntica com e sem a opção.
- **O que segue acusado:** arquivo mudado ou criado e commit novo no aninhado, e o link pelo destino em toda pasta vigiada. A configuração do projeto que mandava calar o aninhado deixa de calar o commit novo: nesse ponto o aviso aumenta.
- **Declaração:** o corpo do PR e o fragmento declaram o afrouxamento e as perdas; falta só o caso de A1, que não esconde mudança de arquivo.

## Detalhe dos achados
- A1: severidade informativa, esforço P, dono `tech-lead`. Correção mínima: somar o caso à lista do fragmento e do corpo do PR.
- A2: severidade informativa, esforço P, dono `tech-lead`. Correção mínima: levar a mesma lista à seção do `vigia`.

## Provas e ferramentas
- CI do head: suíte (10 partes), mutação da spec do PR, instalação e catraca verdes; só `bateria` espera o parecer.
- Rodado aqui: `tests.test_vigia_git_neutro` (9 testes, OK) e a sonda local de nove casos.
- Riscos aceitos: nenhum por este parecer; o rótulo do afrouxamento é do dono.
