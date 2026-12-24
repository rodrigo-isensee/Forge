---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-rede-do-forge-check
commit: 9ec3012202f1bac08e017c5f3ea83c501211e186
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, rede do forge-check (E900.61, PR 1743)

## Gatilhos
Gatilhos: arquivo protegido do controle (`bin/forge-check`), uso de credencial

## Achados

- A1 (bloqueante) tests/test_brief_forma_aceita.py:159 · o caso 7 falha no head e passa na base (reproduzido aqui e no CI, parte 4/10): a cópia de teste não leva `forge_pareceres.py`, que o `git()` agora carrega na rede, e o comando sai com 2. Correção: copiar também esse módulo no teste
- A2 (recomendado) changelog.d/v052-rede-do-forge-check.md:2 · o texto não diz que `git://` e os transportes por programa (`<nome>::`) deixam de funcionar, também quando são do usuário, e nesse caso a falha sai sem aviso (reproduzido). Correção: uma frase no fragmento

## Sondas

- S1 · python3 -m unittest tests.test_brief_forma_aceita.EscritaDoDestino · espera: 11 testes OK, como na Base-sha · obtido: 1 falha no caso 7, "bin/forge_pareceres.py ausente ao lado do forge-check; nada feito"

## Parecer
Reprovado pelo A1, um teste existente que o diff quebra. A proteção em si está certa: nenhum achado de segurança bloqueia.

afrouxamento real: não. O PR só tira poder da config da cópia e fecha transportes que a base aceitava. Nenhuma guarda, teste ou invariante sai. O rótulo que a catraca pede vem do arquivo protegido.

**Alcance do A1:** `bin/forge-check:702` carrega o módulo antes do comando de rede; sem ele ao lado, `modulo_do_bin` encerra o programa (`bin/forge-check:13958`). A instalação normal leva o `bin/` inteiro, então o defeito aparece só em cópia parcial, como a desse teste. Parar é a falha fechada certa; não troque por seguir sem a proteção. Esforço: P. Dono: o autor do PR.

**Algum meio de execução definido na cópia ainda vale em `ls-remote` ou `fetch`?** Não encontrei nenhum. Comparei o git comum, a Base-sha e o head em repositórios de brinquedo, nos dois comandos, com um programa inofensivo que só deixa uma marca. Em 23 configurações o git comum roda o programa da cópia; no head, nenhuma o roda. Elas cobrem:
- ssh, programa de senha (com e sem `SSH_ASKPASS` no ambiente), ajudante de credencial (geral, por endereço e com nome vazio) e apelido;
- transporte por programa (direto, por `insteadOf`, por `vcs` e pelo formato antigo de remoto) e comando de proxy do `git://`;
- config da worktree e três formas de `includeIf`;
- submódulo, clone parcial, refs alternativos, pasta de ganchos e monitor de arquivos.

O `uploadpack` e a manutenção automática têm a prova nos testes do diff, que rodei. Paginador e gancho definido na config não rodaram nem no git comum daqui, então a sonda deles não prova nada: o paginador só roda em terminal, e o gancho é provado pelo CI.

**`url.*`, `http.*` e proxy da cópia seguram o PR?** Não. O comportamento é o da base, medido nos dois lados; o PR não o cria nem o amplia, e o texto dele o declara. O `http.<endereço>.extraheader` precisa seguir valendo, porque o checkout do CI o usa.

**Recusar os outros transportes quebra uso legítimo?** Quebra um uso raro: o `git://`, sem cifra nem autenticação, e os ajudantes de transporte instalados pelo usuário. É aceitável, porque a falha é fechada, só atinge as leituras do `forge-check` e não muda o git que a pessoa roda à mão. Falta dizer no changelog (A2).

**`uploadpack` na cópia e no usuário ao mesmo tempo:** vale o padrão do git, nunca o da cópia. Definido só pelo usuário, o dele segue valendo. Aceitável: o valor que sobra é o seguro.

**O que é do usuário segue valendo?** Sim, por sonda ou pelos testes do diff: ssh, ajudante de credencial, `SSH_ASKPASS` do ambiente, `uploadpack`, `insteadOf` e proxy. Config que não se lê para o comando (`bin/forge_pareceres.py:430`). O aviso traz o nome da chave, sem o valor nem a conta do endereço (`bin/forge_pareceres.py:445`).

**Mutantes:** li os 22 das três specs contra os testes que declaram; não os rodei aqui. Cada um muda a guarda que cita, e a queda esperada vem do comportamento que ela protege. Um cai de modo indireto: o que faz todo comando ler a config da rede (`bin/forge-check:701`) cai por erro na tabela de opções, antes da contagem de processos. A guarda segue provada. A mutação das três specs está verde no CI.

**Testes rodados aqui:** `RedeDoUsuario`, `GitNeutro`, `GanchoDaConfig` e `GitLidoSemProgramaDaCopia`: 78 testes, OK, 1 pulado pela versão do git. `EscritaDoDestino`: 11 testes, 1 falha no head e nenhuma na Base-sha.

**CI do head:** nove das dez partes da suíte, a mutação e a instalação verdes; a parte 4/10 vermelha pelo A1.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, testes do diff e sondas locais, com git 2.53.0. Lacuna: git mais antigo ou mais novo que esse não foi medido aqui.
