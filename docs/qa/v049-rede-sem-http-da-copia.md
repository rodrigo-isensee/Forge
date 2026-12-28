---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-rede-sem-http-da-copia
commit: f1a10286d69bce5bc90989b45b9badd06f917754
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-28
---
# QA: v049 E1.4274, leitura de rede com a configuração http de quem roda (PR 1902)

Base do diff: `8ba91a49d5efc642403cbed43390a9b51f69afd5`. Ambiente local: Linux, git 2.53.0.

afrouxamento real: não. As chaves de http, proxy e ganchos da cópia deixam de valer na leitura de rede. Da cópia seguem o que só restringe (verificação do TLS ligada, desvio desligado) e o cabeçalho de credencial do checkout do CI, como antes. A leitura interna passa a aceitar o proxy e a autoridade do TLS da configuração de quem roda, que não é a da cópia. No teste que já existia, só a montagem mudou, sem afirmação removida, e os três mutantes editados foram realinhados ao código novo. Nota: uma opção de TLS definida só na cópia, mesmo restritiva (versão mínima, cifras), também deixa de valer e fica a de quem roda.

- ci: f1a10286d69bce5bc90989b45b9badd06f917754 verde
<!-- gh pr checks 1902 no head: tudo verde, fora os dois checks de espera (parecer e rótulo), antes do parecer dos outros portões -->

## Achados

- A1 (recomendado) bin/forge_pareceres.py:429 · quando a chave da cópia não vale e a leitura interna falha, ela só devolve o código, sem mensagem; o aviso sai no forge-check e no forge-contador. Quem cai no ref local por falha de rede segue calado, como antes
- A2 (recomendado) bin/forge_pareceres.py:487 · chave numérica de keep-alive definida só na cópia faz as três leituras falharem (o git recusa o valor vazio posto no lugar); falha fechada, com aviso no forge-check e no forge-contador; tirar a chave da cópia resolve

## Plano (cenários)

| CT | Cenário | Como |
|---|---|---|
| CT-01 | a leitura funciona com a configuração de quem roda | testes do PR: proxy pela configuração e pelo ambiente, credencial, autoridade do TLS |
| CT-02 | a configuração da cópia não vale | testes do PR: proxy, include e worktree, TLS, endereço resolvido, cookies, ganchos |
| CT-03 | a falha avisa | teste do PR e sonda local das três leituras |
| CT-04 | git anterior ao 2.54 | módulo novo na máquina local (2.53) e no CI (2.56.1) |
| CT-05 | bordas: configuração ilegível, chave inofensiva, remoto fora do padrão | testes do PR e sonda local de 22 chaves http na cópia |

Permissões e acessibilidade: sem tela; `n/a`.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Vale a configuração de quem roda | test_proxy_do_usuario, test_credencial_do_usuario, test_valor_de_cada_chave, test_proxy_do_ambiente_pelo_protocolo | endereço do remoto, ordem das variáveis de proxy | passou |
| A configuração da cópia não vale | test_proxy_da_copia, test_proxy_da_copia_por_include_e_na_worktree, test_certificado_que_so_a_copia_aceita, test_endereco_resolvido_pela_copia, test_arquivo_de_cookies_da_copia, test_gancho_da_config_da_copia, test_gancho_desligado_pelo_nome_em_qualquer_git | escopo local, worktree e include | passou |
| A falha avisa, não passa calada | test_certificado_que_so_a_copia_aceita, test_config_ilegivel_nao_roda, sonda local | falha fechada | passou no forge-check e no forge-contador; A1 |
| Bordas | test_chave_inofensiva_da_copia_nao_quebra, sonda local | chave sem efeito na rede | passou nas chaves do teste; A2 |

## Git novo e git antigo

- O caso que depende do git 2.54 é o `test_gancho_da_config_da_copia`. Ele não é pulado: afirma que o gancho roda no git comum se e só se a versão for 2.54 ou mais nova.
- No CI ele rodou: log da `suíte (python 3.12, parte 1/10)`, job 161928546873, com `suite-paralela: unidade test_rede_sem_http_da_copia 28.0 s`, `git version 2.56.1`, `0 pulado(s)`, `Ran 1583 tests` e `OK`.
- Em git antigo (2.53, local) o caso passa: o gancho por configuração não existe ali e a leitura segue. Nessa versão o vermelho desse caso contra a base vem da falta da autoridade do TLS, não do gancho; o desligamento pelo nome é provado em qualquer versão pelo `test_gancho_desligado_pelo_nome_em_qualquer_git`.

## Mensagens de falha

Saída da sonda local, com uma chave de TLS só na cópia:

- forge-check: `o git ls-remote falhou sem usar o que a config desta cópia define (http.sslcainfo); se você precisa disso, grave a chave na sua config (git config --global; para uma pasta só, um includeIf nela) e tire-a da cópia`
- forge-contador: `não li a develop do origin; conte por uma ref local com --ref (...)`, seguido do erro do git e da mesma frase.
- leitura interna: código 128, sem mensagem (A1).

As duas mensagens dizem o que houve e o próximo passo, em termos neutros e sem o valor da chave da cópia. O teste do PR afirma a chave só na mensagem da última leitura (forge-contador); a do forge-check foi conferida pela sonda.

## Resultado real

- `python3 -m unittest tests.test_rede_sem_http_da_copia -v`: `Ran 13 tests in 52.471s`, `OK`.
- `python3 -m unittest tests.test_forge_pareceres`: `Ran 250 tests in 192.110s`, `OK`.
- A suíte completa é a do CI do mesmo sha, não rodada aqui.

Vermelho antes do verde (`bin/forge-testes --vermelho 8ba91a49d5efc642403cbed43390a9b51f69afd5 --modulos test_rede_sem_http_da_copia`):

```
vermelho: base=8ba91a49d5ef head=f1a10286d69b módulos=test_rede_sem_http_da_copia (restrito por --modulos)
revertidos à base: bin/forge_pareceres.py, changelog.d/v049-rede-sem-http-da-copia.md
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_arquivo_de_cookies_da_copia · H=ok · B=falha · prova (asserção)
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_certificado_que_so_a_copia_aceita · H=ok · B=falha · prova (asserção)
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_chave_inofensiva_da_copia_nao_quebra · H=ok · B=falha · prova (asserção)
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_config_ilegivel_nao_roda · H=ok · B=falha · prova (asserção)
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_credencial_do_usuario · H=ok · B=falha · prova (asserção)
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_endereco_resolvido_pela_copia · H=ok · B=falha · prova (asserção)
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_gancho_da_config_da_copia · H=ok · B=falha · prova (asserção)
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_gancho_desligado_pelo_nome_em_qualquer_git · H=ok · B=falha · prova (asserção)
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_proxy_da_copia · H=ok · B=falha · prova (asserção)
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_proxy_da_copia_por_include_e_na_worktree · H=ok · B=falha · prova (asserção)
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_proxy_do_ambiente_pelo_protocolo · H=ok · B=falha · prova (asserção)
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_proxy_do_usuario · H=ok · B=falha · prova (asserção)
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_valor_de_cada_chave · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=13
```

Mutação: a do CI, por decisão do brief (não rodada aqui). Jobs `mutação (specs do diff)`, todos verdes:

| Spec em tests/mutantes/ | Mortos | Sobreviventes ou sem veredito |
|---|---|---|
| v049-rede-sem-http-da-copia.json | 8 | 0 |
| v049-rede-sem-http-da-copia-2.json | 8 | 0 |
| v049-rede-sem-http-da-copia-3.json | 3 | 0 |
| v049-git-lido-sem-programa-da-copia.json | 16 | 0 |
| v052-rede-do-forge-check-3.json | 8 | 0 |
| v052-rede-do-forge-check-5.json | 2 | 0 |

`bin/forge-mutante --cobertura --base 8ba91a49d5efc642403cbed43390a9b51f69afd5`: `rc=0`, nenhuma linha de guarda mudada sem mutante declarado.
