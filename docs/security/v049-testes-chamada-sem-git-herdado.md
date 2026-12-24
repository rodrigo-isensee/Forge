---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-testes-chamada-sem-git-herdado
commit: 81dec581a4384572656563a3302285dc85d0376e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049-testes-chamada-sem-git-herdado (E1.3778, PR 1711)

Primeira rodada, sobre `f67f69b2..81dec581`: 6 arquivos, 41 linhas a mais e 4 a menos. Só teste e fragmento; nenhuma linha de produção.

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; o `forge-check classe` dá C, por teste de controle (`tests/test_parecer_conteudo.py`), e pede os três pareceres.

## Achados

## Respostas ao brief
**O ambiente limpo tira algo de que algum controle precisa? Não.**
- `sem_git_herdado()` (`tests/ambiente_git.py:58`) tira só as `GIT_*` e põe de volta as três chaves que desligam a manutenção automática. Sonda local: nenhuma variável fora de `GIT_*` saiu, entrou ou mudou. As `FORGE_*` e a raiz da sessão chegam à ferramenta como antes.
- O ponto único de `git` da ferramenta (`bin/forge-check:684`) já descarta as `GIT_*` herdadas e acrescenta as próprias proteções em cada chamada. Ele só aproveita as `GIT_CONFIG_*` em `ls-remote` e `fetch`. Nenhuma proteção dele vem do ambiente de quem roda a suíte.
- O `brief selar --help` só mostra a ajuda, e `tests/bancada/bancada.py` não lê `GIT_*`.
- Nenhuma asserção dos quatro testes mudou.

**Deixa passar credencial? Nenhuma a mais; passa menos do que antes.**
- As quatro chamadas herdavam o ambiente inteiro. Agora recebem um subconjunto dele, mais as três chaves fixas, que não são segredo.
- Deixam de passar as `GIT_*` que podem levar credencial: configuração por ambiente (cabeçalho de autenticação), programa de senha e comando de conexão. Conferi com valores fictícios.
- Credencial fora de `GIT_*` que esteja no ambiente de quem roda a suíte continua chegando, como já chegava. O destino é ferramenta local do próprio repositório, e o diff não a imprime nem grava: o teste novo mostra só o `GIT_DIR` e o texto das falhas.

**afrouxamento real: não.** Nenhuma regra, trava, asserção, exceção ou teto muda; o diff acrescenta um teste e reduz o que as chamadas herdam.

**Explorável:** não há achado a classificar.

## O teste novo prova o que diz
Rodei o espião de `tests/test_ambiente_git.py:229` nas quatro chamadas, com `GIT_DIR` e `GIT_WORK_TREE` de uma isca temporária. Repeti com `sem_git_herdado` neutralizada em memória, o que equivale a chamar sem `env=`:

| Teste | Execuções da ferramenta | Com a isca, no head | Com a isca, sem a correção |
|---|---|---|---|
| `test_parecer_conteudo` | 1 | 0 | 1 |
| `test_comportamento` | 1 | 0 | 1 |
| `test_aq1_texto` | 1 | 0 | 1 |
| `test_bancada` | 1 | 0 | 1 |

Com esse resultado, a comparação de `tests/test_ambiente_git.py:308` não passa em nenhuma das quatro sem a correção. A isca do teste é sempre temporária; ele não aponta para o repositório real.

## Limites, sem achado
- O teste cobre as quatro chamadas pelo nome; chamada nova sem `env=` nesses arquivos não é acusada. O corpo do PR declara isso.
- A mudança é preventiva, como o corpo do PR diz: o autor não reproduziu dano na isca antes dela. Não repeti essa medição.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do head revisado (run 51552578716, `headSha` igual, `success`), com suíte 1 a 10, instalação, mutação das specs do diff, verificações longas, teto de pulados e catraca em `pass`. Pendente só `bateria (espera parecer)`.
- ci: 81dec581a4384572656563a3302285dc85d0376e verde

Rodei `RepositorioHerdado` e os quatro módulos tocados (64 testes, OK) e as duas sondas acima. Não rodei a suíte inteira nem a mutação localmente. O `gitleaks` não está no PATH; na leitura, o diff não traz segredo nem dependência.
