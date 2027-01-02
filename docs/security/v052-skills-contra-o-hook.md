---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-skills-contra-o-hook
commit: 17ccd46ea99828727e85a476feaaefba523aa5db
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, E900.1785 (PR 2094, revalidação por delta)

**Aprovado**, sem achado novo. Os dois recomendados da rodada anterior estão resolvidos.

Gatilhos: nenhum

afrouxamento real: não. O delta só muda o teste do item e o fragmento de changelog; nenhuma linha de hook, de configuração, de regra ou de outro teste muda. As 16 ordens conferidas antes seguem as mesmas 16, e nenhum caminho saiu da lista de não conferidos, que foi de 79 para 147.

- ci: 17ccd46ea99828727e85a476feaaefba523aa5db verde

Delta lido: be7b7cc1b4f71fa414f62b00e981e2ac21fc83f6..17ccd46ea99828727e85a476feaaefba523aa5db, 2 arquivos.

## Sondas
- S1 · leitor do head anterior e leitor novo sobre o repositório · espera: nenhuma ordem nem dúvida perdida · obtido: 16 e 16 conferidas, as mesmas; 79 e 147 não conferidas, nenhuma sumiu
- S2 · `.gitignore` de skills/qa-testing/SKILL.md:43 · espera: sai como não conferido · obtido: sai
- S3 · frase com ESC, sino, C1, U+202E, U+2066 e U+200B, e ESC no nome do caminho · espera: controle trocado · obtido: todos viram `?`, na frase e no caminho
- S4 · leitura sem as ordens de skills/, depois sem as de agents/ · espera: reprova e mostra a lista · obtido: reprova com a lista nos dois casos
- S5 · os 6 testes do módulo com auditoria de processo, rede e escrita · espera: nada fora da pasta temporária · obtido: 6 verdes, 0 processos, 0 conexões, 0 escritas fora; hooks/conformidade.json igual
- S6 · saída do teste verde · espera: só a contagem · obtido: uma linha, 16 conferidas e 147 não conferidas
- S7 · "O `tech-lead` confere e o dev grava em X" · espera: não conferido · obtido: não conferido
- S8 · "O `tech-lead` confere e o próprio dev grava em X" · espera: atribuído ao tech-lead, o limite da docstring · obtido: atribuído ao tech-lead
- S9 · 10 linhas repetitivas de 100 mil caracteres · espera: sem explosão de tempo · obtido: a pior leva 0,07 s

## Detalhe dos achados
**A1 da rodada anterior (controle de terminal): resolvido.** `nao_conferidos` (tests/test_skills_contra_o_hook.py:87) troca por `?` todo caractere de categoria C na linha inteira. Provas: S3 e o teste da linha 142.

**A2 da rodada anterior (link seguido): resolvido.** A linha 53 compara o caminho resolvido com o esperado; se diferem, o arquivo não é aberto e sai na lista como `não seguido`. Prova do arquivo que é link: o teste da linha 142. A pasta que é link foi conferida só por leitura: a comparação é do caminho inteiro, então vale para ela também. O repositório não tem link versionado em agents/, skills/ nem stacks/.

**Bloqueante do QA (caminho não reconhecido): resolvido.** `caminhos` (linha 39) junta o padrão antigo, o que está no lugar do alvo, o que tem cara de arquivo e o caminho sem crases. Provas: S1, S2 e o teste da linha 133, com 10 casos.

**Piso por pasta, lista só na falha e mensagem: conferidos.** Provas: S4, S6 e a asserção da linha 118. Hoje são 15 ordens conferidas em agents/ e 1 em skills/.

**Papel atribuído errado: basta para este item.** O sujeito colado ao verbo é notado (S7); com uma palavra no meio, não (S8), e a docstring diz isso. O erro não abre permissão: o teste só lê texto, e quem barra a escrita é o hook, na hora, pelo papel real. O pior efeito é um texto errado passar no teste e o agente ser recusado depois, ou uma frase correta reprovar, com a mensagem dizendo como consertar.

**Tempo, sem ação.** Uma linha com milhares de ordens repetidas cresce ao quadrado (2000 ordens, 4,2 s), como já era no head anterior (3,5 s). A maior linha de hoje tem 2714 caracteres, e quem enviasse uma assim só atrasaria o CI do próprio PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do delta inteiro e sondas locais em pasta temporária. Sem suíte e sem mutação locais, como o brief manda; a suíte é a do CI citado.

## Rodada anterior (E900.1769, head be7b7cc1b4f71fa414f62b00e981e2ac21fc83f6, 2027-01-01)
**Aprovado**, com duas recomendações não exploráveis.

Gatilhos: nenhum

afrouxamento real: não. O diff só acrescenta um teste e um fragmento de changelog. Nenhuma linha de hook, da configuração do hook, de regra, de `tests/config.json` ou de outro teste muda, e a suíte passa a exigir mais.

CI verde em be7b7cc1b4f71fa414f62b00e981e2ac21fc83f6.

### Achados daquela rodada
- A1 (recomendado) tests/test_skills_contra_o_hook.py:81 · não explorável: a frase lida vai crua ao stderr, com controle de terminal e inversão de direção (S4). No texto de hoje não há nenhum. Correção: trocar por `?` todo caractere de categoria C, como `sem_controle` em bin/forge-mutante:1082, com um caso de teste
- A2 (recomendado) tests/test_skills_contra_o_hook.py:37 · não explorável: um link em skills/ ou agents/ é seguido, e a linha do arquivo de fora que fale de gravar sai na lista (S5). Hoje não há link versionado nessas pastas. Correção: recusar ou pular o arquivo que é link

### Sondas daquela rodada
- S1 · os 4 testes do módulo com auditoria de processo, rede, `exec` e escrita · espera: nenhum processo, nada executado do texto, escrita só na pasta temporária · obtido: 4 verdes, 0 processos, 0 conexões, 0 `exec`, 29 escritas, todas na pasta temporária
- S2 · resumo sha256 de hooks/conformidade.json antes e depois · espera: igual · obtido: igual
- S3 · saída do teste no head · espera: sem controle, sem pasta do usuário e sem raiz da cópia · obtido: nenhum dos três; 16 conferidas e 79 não conferidas
- S4 · frase de mentira com ESC, sino, C1 e U+202E, impressa pelo teste · espera: controle trocado · obtido: os bytes saem crus (A1)
- S5 · link em skills/ para um arquivo de fora com uma frase de gravação · espera: não lido · obtido: a frase entra na lista de não conferidos (A2)
- S6 · 7 linhas repetitivas de 50 mil a 108 mil caracteres · espera: sem explosão de tempo · obtido: a pior leva 0,11 s

### Detalhe daquela rodada
**O texto das skills é executado?** Não. Ele passa por expressões regulares e chega ao hook só como nome de caminho. `conformidade.escrita_barrada` (hooks/conformidade.py:5222) só lê: não grava, não abre processo, não lê a entrada padrão. S1 confirma.

**Grava fora da pasta temporária ou muda o hook?** Não (S1, S2). Os textos de mentira usam nomes fixos dentro de pasta temporária, que é apagada ao fim. O caminho lido da skill nunca é aberto para escrita.

**A saída mostra dado da máquina?** Hoje, não (S3). A mensagem de recusa usa só o nome da raiz de mentira e o caminho como está na skill, com `~` sem expandir. A exceção possível é o A2.

**A1.** Severidade: baixa. Quem põe um controle numa skill precisa de um PR, e o mesmo PR já pode mudar o código que a suíte roda; não ganha nada novo. O efeito seria só enganar quem lê a saída. A mensagem de reprovação não tem o problema: a lista sai escapada pela própria asserção. Esforço: P. Dono: tech-lead.

**A2.** Severidade: baixa, pelo mesmo motivo. Esforço: P. Dono: tech-lead.

As duas cabem na volta já aberta pelo QA.

### Riscos aceitos e ferramentas daquela rodada
Nenhum risco aceito. Leitura do diff inteiro e sondas locais em pasta temporária. Sem suíte e sem mutação locais, como o brief manda; a suíte é a do CI citado. Sem dependência nova, segredo, workflow ou configuração no diff.
