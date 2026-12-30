---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-leitura-com-proxy
commit: 1c14a5f5a104ac2e03dab8a88aa36fe8dd58d4f4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, leitura do origin pelo proxy do ambiente (E900.1201, PR 2022)

## Gatilhos
Gatilhos: arquivo protegido do controle (`bin/forge_pareceres.py`), configuração vinda do ambiente

## Achados

- A1 (recomendado) bin/forge_pareceres.py:422 · não explorável: valor de proxy do ambiente fora de UTF-8 encerra a leitura com erro de decodificação (reproduzido), em vez da recusa com a mensagem. Falha fechado: nada é aprovado. Correção: tratar o erro como leitura sem resposta

## Sondas

## Parecer
Aprovado, sem bloqueante.

afrouxamento real: não. O ambiente passa a escolher só o caminho da rede, o que a variável `https_proxy` já permitia. A conferência do certificado, o endereço do `origin`, os protocolos aceitos e a recusa sem resposta não mudam.

**O proxy do ambiente troca o que é lido do `origin`?** Não, só o caminho.
- O endereço segue o da cópia: `url.*.insteadOf` e `remote.*` do ambiente ficam fora (teste `test_o_insteadof_do_ambiente_nao_desvia_o_origin`).
- Em https, o proxy só abre o túnel. Com um certificado não confiável e a conferência desligada no ambiente e na cópia, a leitura recusou (sonda local).
- `origin` em http, onde um proxy poderia trocar o conteúdo, segue recusado pela lista de protocolos (`bin/forge_pareceres.py:467`; sonda local). ssh e arquivo não usam essas chaves.
- Proxy que não responde ou que recusa dá recusa, nunca lista vazia (`test_sem_a_chave_recusa`, `test_origin_que_nao_responde_recusa_com_o_proxy_certo`).

**O que passa e o que é descartado**

| Do ambiente do git | Resultado |
|---|---|
| `http.proxy` e `http.proxyAuthMethod`, gerais ou de um endereço | passa |
| `credential.*`, `safe.directory`, programa, apelido | descartado |
| `url.*`, `remote.*` | descartado |
| outras `http.*`: cabeçalho, cookie, TLS, chave e certificado do proxy | descartado |
| `include.path`, `includeIf` e os arquivos que o ambiente aponta | descartado |

A expressão é fechada nas duas pontas (`bin/forge_pareceres.py:56`) e aplicada ao nome que o git já normalizou. Nas sondas, a chave com quebra de linha e a contagem inválida não trouxeram par nenhum, e o valor com quebra de linha seguiu como um valor só, sem criar outra chave. O proxy que a cópia define continua sem valer: vence o do ambiente.

**Credencial do proxy:** o valor segue por variável de ambiente, fora dos argumentos do comando (`bin/forge_pareceres.py:449`), e o aviso de falha cita só nomes de chave.

**A1:** severidade informativa. Quem controla o ambiente só impede a própria leitura, o que já conseguia com um proxy inexistente. O `publicar` trata o erro como recusa (`bin/forge-check:5272`). Esforço: P. Dono: o autor do PR, ou cartão do tech-lead.

**Testes rodados aqui:** `tests/test_leitura_com_proxy.py`, 7 testes, OK. Suíte e mutação lidas do CI.

- ci: 1c14a5f5a104ac2e03dab8a88aa36fe8dd58d4f4 verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, teste do diff e sondas locais com proxy, servidor e configuração de mentira; nenhuma credencial real foi lida.
