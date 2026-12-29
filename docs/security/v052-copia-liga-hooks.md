---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-liga-hooks
commit: f648d678aa771649edbef2d14fd972bc2ebd2883
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: a cópia nova nasce com os hooks ligados (PR 1944, volta 1, E900.708)

Escopo: delta `fc25ba840f4b..f648d678aa77`, lido inteiro. O que pesa é o par novo em `FIXAS` (`hooks/salvar.py:35`).

- ci: f648d678aa771649edbef2d14fd972bc2ebd2883 verde

afrouxamento real: não. A lista de config aceita ganha um par exato, de chave e valor, que o próprio clone grava e que o git do salvamento anula em toda chamada (`hooks/salvar.py:26`). Outro valor da mesma chave segue recusado, e nenhuma regra protegida muda.

## Gatilhos
Gatilhos: configuração, hook que roda fora do sandbox

## Achados

## Sondas

## Achados da rodada anterior
- A1: corrigido. A cópia que nasce com os hooks ligados volta a ser salva ao parar o agente (`hooks/salvar.py:35`), com teste que roda o hook inteiro (`tests/test_salvar_clone_forge_copia.py:95`).

## O que foi conferido
- **Nenhum hook da cópia roda no salvamento:** o hook inteiro, como processo, em cópia criada pelo clone do head, com 24 nomes de hook do git em `.githooks` e em `.git/hooks`. Em sete situações (mudança, remoção, arquivo novo preparado, mudança desfeita, ignorado fora do índice, nada mudado, repositório aninhado), nenhum rodou. No mesmo repositório, o commit comum rodou seis deles: a sonda detecta a execução.
- **Nenhuma outra chave passa:** 991 chaves de config com 20 valores cada, antes e depois da volta. A única diferença é `core.hooksPath=.githooks`; nada deixou de ser aceito.
- **Variações do par, em config de verdade:** valor com barra no fim, sem valor, com quebra de linha, repetido com outro valor ou em subseção: recusados. O par exato ao lado de include, filtro, monitor de arquivos, hook por config ou config por worktree: recusado.
- **Emenda da ADR 0003:** os quatro pares descritos são os de `FIXAS`, e a razão dada para o último é o que o código faz.
- **`ligar_hooks` (`bin/forge-copia:357`):** o ramo novo só avisa, sem gravar nada, quando a config do usuário já aponta a mesma pasta; a cópia de revisão continua saindo antes de qualquer gravação.
- **Testes:** `tests/test_salvar_clone_forge_copia.py` e `tests/test_forge_copia.py`, 186 testes, OK. A mutação do diff está verde no CI e inclui a retirada do par e a da anulação dos hooks.

## Riscos aceitos e ferramentas
Nenhum risco novo pede aceite do usuário. O clone sem `--revisao` segue como na rodada anterior. Leitura do diff e sondas locais em repositórios temporários, com hook inofensivo.
