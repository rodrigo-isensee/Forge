---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-config-chave-e-valor
commit: 6c943d127ef18c331e2db422d9e010afddfff441
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.735 (PR 1948)

Aprovado na segunda passada: o hook lê os argumentos do `git config` na ordem do git, e a opção que ele não conhece conta como gravação.

Gatilhos: controles do Forge (`hooks/conformidade.py`).

- ci: 6c943d127ef18c331e2db422d9e010afddfff441 verde

## O que foi conferido
1. **O delta.** Dois commits do autor desde 7af1eb74ec918a8fda510919cd320b46eb8c875a e a junção da develop, que não trouxe mudança feita à mão nem tocou os arquivos do item.
2. **O achado da primeira passada:** corrigido. As mesmas formas foram passadas pelo hook inteiro neste head e têm o resultado esperado; os testes do item as guardam.
3. **A lista positiva** (`hooks/conformidade.py:317-320` e `:3946-3948`). Só as opções conhecidas como leitura ou neutras deixam de contar como gravação; na dúvida, a chave é qualquer palavra da linha, e `--worktree` não libera.
4. **As leituras.** As formas usuais de leitura seguem aceitas no hook inteiro.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Parte das formas que a develop recusa passa a ser aceita, porque o hook agora separa como o git a opção, o valor dela e a chave. Na amostra desta revisão, nenhuma delas gravou chave protegida na configuração compartilhada. A lista de chaves protegidas não mudou.

## Provas
- Amostra própria, com semente fixa: 195.216 formas distintas comparadas entre a develop e este head. Todas as 267 que passaram de recusadas a aceitas, e mais 12.174 aceitas nas duas versões, rodaram no git 2.53.0, em repositório descartável com configuração própria: nenhuma mudou chave protegida na configuração compartilhada.
- Controle da medição: nove formas que o hook recusa, rodadas no mesmo repositório, mudaram a chave, e a medição acusou as nove.
- Segunda amostra, de 9.000 formas aceitas, para objeto de troca e chaves do merge: nenhuma gravou.
- Hook inteiro, com o comando recebido como dado: 32 formas, todas com o resultado esperado.
- `tests/test_hooks_conformidade_formas.py`: 32 testes, `OK`, na cópia de revisão.
- Suíte e mutação das specs do PR: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais e o arquivo de testes do item. A amostra é sorteada além de duas opções por linha e vale para a versão do git citada. A contagem do autor não foi refeita: o vocabulário desta amostra é outro.
