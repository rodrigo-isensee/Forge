---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-rede-sem-http-da-copia
commit: f1a10286d69bce5bc90989b45b9badd06f917754
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049 E1.4273 (PR 1902, leitura de rede sem o http da cópia)

Gatilhos: controle do Forge (`bin/forge_pareceres.py`, arquivo protegido), segredos e configuração (credencial e TLS da leitura de rede).

## Afrouxamento
afrouxamento real: não. Nenhuma chave que a cópia já não decidia passou a valer dela, e as de http, de proxy e de gancho deixaram de valer. A única leitura que cresce é a do `git_lido`, que aceita o proxy e a autoridade do TLS da configuração global de quem roda; essa mesma configuração já fornecia o ajudante de credencial, que é um programa, então a fonte não ganha poder novo. O rótulo é pedido só porque o arquivo é de controle.

## Os dois pontos deixados para a segurança
- **Cabeçalho http da cópia que segue valendo** (`bin/forge_pareceres.py:466`): aceito. É onde o checkout do CI grava a credencial dele; tirá-lo quebraria a leitura no CI. Não muda o endereço nem a conferência do certificado, e já valia antes deste PR.
- **Proxy e autoridade do TLS de quem roda** (`bin/forge_pareceres.py:387`): aceito. A lista é positiva, não segue inclusão, não traz a chave que desliga a conferência do certificado, e o valor vai pelo ambiente, fora da linha de comando.

## Resíduos declarados
- Cabeçalho http da cópia: não explorável além do que a cópia já decide.
- Cópia que define a própria autoridade de TLS: não explorável; a leitura falha fechada, com aviso do `forge-check` e do `forge-contador`.
- Endereço do `origin` e apelidos de URL da cópia: anteriores a este PR e fora do item; quem os muda já escreve na configuração da cópia. O PR não os alarga.
- Ferramentas que chamam o git por conta própria: anteriores e fora do item; não avaliadas uma a uma.
- Gancho da configuração só no git 2.54 ou mais novo: não explorável; o valor que o desliga é conferido em qualquer versão, e o comportamento, no CI.

## Recusas de hook ao autor
O diff tem 10 arquivos: o módulo, o fragmento, dois arquivos de teste e seis especificações de mutante. Nenhum hook, prova da suíte ou parecer foi tocado. Em `tests/test_forge_pareceres.py` nenhuma afirmação saiu, e os três mutantes antigos só acompanham o texto novo da mesma guarda. O contorno não escondeu nada no diff.

## Achados
- A1 (recomendado) bin/forge_pareceres.py:487 · chave booleana de http que o usuário grava sem valor não mantém o sentido ao ser repassada (reproduzido em servidor local); não é regressão. Correção: distinguir a chave sem valor da vazia e repassá-la como `true`, com um caso em `test_valor_de_cada_chave`.

## Sondas

## Detalhe dos achados
A1: severidade baixa, esforço P, dono: o autor do PR. Pede uma forma rara na configuração de quem roda; não atinge o `git_lido`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados aqui, um módulo por vez: `tests/test_rede_sem_http_da_copia.py` (13 testes, OK) e `tests/test_forge_pareceres.py` (250 testes, OK), mais sondas contra servidores locais. Suíte e mutação: as do CI do head. Medido só em Linux, com git 2.53.

- ci: f1a10286d69bce5bc90989b45b9badd06f917754 verde
