---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-rede-do-forge-check
commit: 35f9e2363935a76f464d23892fe5a53f8c535485
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, rede do forge-check (E900.61, PR 1743), reavaliação da 2.ª rodada

- ci: 35f9e2363935a76f464d23892fe5a53f8c535485 verde

## Gatilhos
Gatilhos: arquivo protegido do controle (`bin/forge-check`), uso de credencial

## Achados
- A1 (bloqueante) bin/forge_pareceres.py:444 · explorável: S1. A lista fixa de protocolos anula o `protocol.<x>.allow=never` e o `protocol.allow=never` da config do usuário no `ls-remote` e no `fetch`; a base os respeitava. Reproduzido com arquivo, http e ssh. O fragmento não o declara
- A2 (recomendado) bin/forge_pareceres.py:446 · o aviso, novo neste PR, só mascara o nome da chave na forma `//conta@`; nas outras formas a parte do meio do nome sai inteira na saída de erro. Reproduzido; valor de chave não sai

## Sondas
- S1 · config do usuário com `protocol.http.allow=never`, `origin` em http local: `git()` do forge-check com `ls-remote origin` · espera: 128 e nenhum pedido ao servidor, como na base · obtido: 0 e 2 pedidos ao servidor
- S2 · a mesma config, com `fetch origin develop` · espera: 128 e nenhum pedido ao servidor, como na base · obtido: 0 e 2 pedidos ao servidor

## Parecer
Reprovado. Este texto substitui o aprovado que publiquei para o mesmo commit. O código não mudou; mudou a avaliação, por dois pontos que o QA achou e que reproduzi na base e no head.

afrouxamento real: sim, num ponto (A1): uma restrição de protocolo definida pelo usuário deixa de valer em dois comandos. O resto do PR segue restringindo a config da cópia.

**Correção do parecer anterior:** ele dizia que o PR só tira poder da config da cópia e fecha transportes. A frase estava errada: a mesma linha que fecha transportes reabre os que o usuário tinha fechado.

## Detalhe dos achados
**A1, severidade baixa, esforço P, dono: autor do PR.** Bloqueia por ser regressão provada de uma proteção escolhida pelo usuário, em arquivo protegido, contrária ao objetivo do PR (a rede ser a do usuário) e sem declaração. A severidade é baixa porque só atinge quem definiu a restrição.
- Também se perde a restrição posta pelo ambiente nas `GIT_CONFIG_*` e a gravada na própria cópia.
- A variável `GIT_ALLOW_PROTOCOL` do ambiente do usuário não é regressão: a base já a descartava, e o resultado é igual nos dois lados.
- Correção mínima: ler as chaves `protocol.*` na leitura de config que a função já faz e tirar da lista de `http`, `https`, `ssh` e `file` o que a config do usuário ou a efetiva recusa; lista vazia vira `none`. Sem processo a mais. Testei a troca em memória: as restrições voltam a valer, e o uso sem restrição não muda.
- Teste a acrescentar: um caso em `RedeDoUsuario` com a restrição por protocolo e a geral, nos dois comandos, com o mutante da guarda.

**A2, severidade baixa, esforço P, dono: autor do PR.** Não bloqueia sozinho: depende de alguém ter gravado um segredo no nome de uma chave e de o comando falhar. Volta junto com o A1.
- Correção mínima: não mostrar a parte do meio do nome em `credential.*` e `remote.*`, só o começo e o fim. O teste `test_aviso_so_na_falha_e_so_com_o_nome_da_chave` passa a esperar essa forma.

As demais conclusões da 2.ª rodada seguem: os achados dela continuam fechados, e nenhum meio de execução definido na cópia foi encontrado valendo nos dois comandos.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas em repositório de brinquedo, com servidor local e config de teste, na base `7fefdd11cd33f4d4df2269402ebb65380c6459d5` e neste commit. Lacuna que segue: só git 2.53.0.
