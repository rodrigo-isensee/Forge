---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-teste-release-sem-git-herdado
commit: 18b3616c9a42b118b3b1e9684388cf65b54aebd3
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, teste da checagem de release sem o git herdado (E900.151, PR 1753)

**Há afrouxamento real: não.** Só mudam um arquivo de teste e o fragmento de changelog; nenhuma asserção, script, regra ou permissão saiu ou ficou mais fraca em relação à develop.

Gatilhos: nenhum na leitura do diff; parecer pedido pelo brief.

- ci: 18b3616c9a42b118b3b1e9684388cf65b54aebd3 verde

## Achados

## Sondas

## Respostas às perguntas do brief
1. **O teste novo só mexe em repositório descartável? Sim.**
   - O `git init` recebe a pasta temporária por argumento e um ambiente sem nenhuma `GIT_*` (`tests/test_conferir_release.py:118`). O processo filho recebe só o `GIT_DIR` da isca (`:119-120`). Se o `git init` falha, `check=True` para o teste antes do filho.
   - Rodei em brinquedo, com `GIT_DIR`, `GIT_WORK_TREE` e `GIT_INDEX_FILE` apontando para um repositório-sentinela que continha a árvore do teste. Cinco casos: como entregue; sem o `env=` na chamada; com o ajudante deixando passar o herdado; com exceção no meio do preparo; com o processo filho morto no meio.
   - Nos cinco, nada mudou no `.git` da sentinela nem nos arquivos versionados. O único arquivo novo foi o cache de compilação em `tests/`, que o git ignora.
   - Com o processo filho morto à força, sobra uma pasta no temporário, sem efeito em repositório.
2. **Alguma guarda de teste ficou mais fraca? Não.** Os testes que já existiam têm as mesmas asserções; muda só o ambiente da chamada em `:73-74`. O teste novo reprovou nas quatro versões estragadas e exige que ao menos um teste tenha rodado (`:122`).
3. **Sobra chamada que ainda herde o ambiente do git? Não.** As seis chamadas a processo do arquivo (`:62`, `:73`, `:118`, `:119`, `:139`, `:148`) passam `env=` montado pelo ponto único (`tests/ambiente_git.py:36` e `:59`), que tira as variáveis que apontam para um repositório. As demais variáveis do ambiente seguem herdadas, como antes.

## Limites
- Testes do diff: os 18 do módulo, `OK`. O `tests/test_ambiente_git.py` passou do tempo que dei a ele aqui (100 s), sem resultado; vale o do CI.
- Sem mutante: a ferramenta não muta arquivo de teste. As versões estragadas acima cumprem esse papel.
- `forge-check pr --previo`: não cumprido, por ordem.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do diff e sondas locais em repositório de brinquedo.
