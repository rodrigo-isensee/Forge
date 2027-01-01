---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-leitura-com-proxy
commit: 1c14a5f5a104ac2e03dab8a88aa36fe8dd58d4f4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, leitura do origin pelo proxy do ambiente do git (E900.1200, PR 2022)

Base `6cfa03ff01fefebadf907e0fa4762364c83f52ce`. Aprovado: a leitura responde atrás do proxy que exige o método do ambiente do git, e das configurações do ambiente só as duas chaves do proxy passam. Um achado de severidade baixa, que vira cartão.

- ci: 1c14a5f5a104ac2e03dab8a88aa36fe8dd58d4f4 verde

Lido em `gh pr checks 2022` no head: as dez partes da suíte, o teto de pulados, a instalação, a mutação das duas specs do diff e a catraca (conferência) passaram. Pendentes só os que esperam parecer ou rótulo.

afrouxamento real: não. O que a leitura aceita como verdade não muda: endereço, ref, credencial, programa e TLS do ambiente do git seguem descartados, e o `origin` sem resposta segue recusando. Passa a responder um caso que antes recusava (rede só pelo proxy do ambiente do git); o proxy por `https_proxy` já era aceito e a conferência do certificado não muda. O proxy do ambiente do git passa a vencer o da config global, como no git. A catraca pede o rótulo porque `bin/forge_pareceres.py` é arquivo de controle.

afrouxamento: não

## Achados

- A1 (recomendado) bin/forge_pareceres.py:422 · Valor de proxy não UTF-8 no ambiente do git faz o git_lido sair por UnicodeDecodeError, não pela Recusa; a base ignorava o ambiente. Falha fechada, entrada sem uso real; o arquivo global já dá o mesmo erro na base.

## Critério → teste → resultado

Não há especificação com `CA-n`; as obrigações são os itens do brief. `T` é `tests/test_leitura_com_proxy.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Leitura atrás do proxy com o método no ambiente, nas duas formas | T: `test_le_com_o_metodo_do_proxy_no_ambiente` | `GIT_CONFIG_COUNT` e `git -c` | passou |
| O endereço do proxy do ambiente vence o global | T: `test_le_com_o_endereco_do_proxy_no_ambiente_do_git` | precedência | passou |
| Só as chaves do proxy passam | T: `test_so_as_chaves_do_proxy_passam`, `test_a_config_da_copia_nao_passa_por_do_ambiente`, `test_o_insteadof_do_ambiente_nao_desvia_o_origin` | endereço, credencial, TLS, programa, `include` | passou |
| Sem a chave, ou `origin` sem resposta, recusa | T: `test_sem_a_chave_recusa`, `test_origin_que_nao_responde_recusa_com_o_proxy_certo` | falha fechada | passou |
| Config da cópia não vence o proxy do ambiente | sonda local | `http.proxy`, de um endereço e `remote.origin.proxy` | passou |
| Ambiente malformado, vazio ou com chave repetida | sonda local | ver abaixo | passou |
| Leitura real do `origin` antes e depois | sonda local | n/a | passou |
| Acessibilidade e permissões de usuário | n/a (sem interface) | n/a | n/a |

## Cenários e resultado real

### Leitura real do origin no sandbox (só leitura)
O ambiente traz `http.proxyAuthMethod` por `GIT_CONFIG_PARAMETERS` e o proxy pelas variáveis de rede. Mesma cópia, mesmo ambiente:

| Módulo | `git_lido` `ls-remote` da develop | `lista_fechada` |
|---|---|---|
| base `6cfa03ff` | 128, sem saída | Recusa: o origin não respondeu |
| head `1c14a5f5` | 0, devolve `6cfa03ff` | `None` (a develop não tem o arquivo da lista) |
| head, sem `GIT_CONFIG_PARAMETERS` | 128, sem saída | Recusa: o origin não respondeu |

### Ambiente malformado, vazio ou repetido (origin local, sem rede)

| Ambiente | Pares repassados | `git_lido` na base e no head |
|---|---|---|
| contagem não numérica, negativa, sem uma chave ou sem um valor; parâmetros com aspas abertas | nenhum | 0 e 0 (o próprio git recusa a config com 128) |
| contagem vazia ou zero; parâmetros vazios | nenhum | 0 e 0 |
| parâmetros malformados junto de contagem boa | nenhum | 0 e 0 (o git também recusa o conjunto) |
| chave repetida, na mesma forma ou nas duas | os dois, na ordem do git; o último vale, como no `git config --get` | 0 e 0 |
| valor vazio; chave sem valor | par com valor vazio, como o git lê | 0 e 0 |
| valor com quebra de linha | um par só; não nasce segunda chave | 0 e 0 |
| valor não UTF-8 | exceção | 0 na base, `UnicodeDecodeError` no head (A1) |

Com rede por proxy e ambiente malformado, a `lista_fechada` recusa sem traceback (três formas, sonda sobre o apoio do teste).

### Teste do pedido
`python3 -m unittest tests.test_leitura_com_proxy -v`: `Ran 7 tests in 6.858s`, `OK`.

### Vermelho antes do verde
```
vermelho: base=6cfa03ff01fe head=1c14a5f5a104 módulos=test_leitura_com_proxy (restrito por --modulos)
revertidos à base: bin/forge_pareceres.py, changelog.d/v052-leitura-com-proxy.md
mantidos no HEAD: tests/mutantes/v052-leitura-com-proxy.json, tests/mutantes/v052-lista-fechada-sem-rede.json, tests/test_leitura_com_proxy.py
tests.test_leitura_com_proxy.LeituraComProxy.test_a_config_da_copia_nao_passa_por_do_ambiente · H=ok · B=erro · prova (API ausente)
tests.test_leitura_com_proxy.LeituraComProxy.test_le_com_o_endereco_do_proxy_no_ambiente_do_git · H=ok · B=falha · prova (asserção)
tests.test_leitura_com_proxy.LeituraComProxy.test_le_com_o_metodo_do_proxy_no_ambiente · H=ok · B=falha · prova (asserção)
tests.test_leitura_com_proxy.LeituraComProxy.test_o_insteadof_do_ambiente_nao_desvia_o_origin · H=ok · B=falha · prova (asserção)
tests.test_leitura_com_proxy.LeituraComProxy.test_origin_que_nao_responde_recusa_com_o_proxy_certo · H=ok · B=falha · prova (asserção)
tests.test_leitura_com_proxy.LeituraComProxy.test_sem_a_chave_recusa · H=ok · B=ok · não prova (passa na base)
tests.test_leitura_com_proxy.LeituraComProxy.test_so_as_chaves_do_proxy_passam · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (API ausente)=1; prova (asserção)=5
```
O que passa na base é o controle do proxy de mentira.

### Mutação
Não rodada aqui (máquina carregada; o brief manda usar a do CI): check-runs `mutação (specs do diff)` de `tests/mutantes/v052-leitura-com-proxy.json` e `tests/mutantes/v052-lista-fechada-sem-rede.json`, ambos `pass` no head. `bin/forge-mutante --cobertura --base 6cfa03ff` lista uma condição Python mudada (`bin/forge_pareceres.py:420`), coberta por dois mutantes declarados. As guardas do diff (lista de chaves, filtro das variáveis, `--git-dir`, `--no-includes`, arquivos anulados e a soma dos pares) têm mutante na spec.

## Não verificado
- O fechamento real não rodou.
- O log dos jobs do CI não foi lido; vale o estado do check-run.
