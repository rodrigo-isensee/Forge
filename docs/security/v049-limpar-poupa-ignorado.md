---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-limpar-poupa-ignorado
commit: 9886cf233e48ada1119cf321d32945f3410c3672
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049-limpar-poupa-ignorado (E1.3476, PR 1682)

O corte faz o que promete: o `--limpar` deixa de apagar o clone com arquivo ignorado que se perderia, e na dúvida o clone fica. Nada que a base segurava passou a sair nas sondas. Sobram casos que já saíam na base e continuam saindo (A1 e A2), sem caminho de ataque realista.

**Afrouxamento real: não.** A leitura antiga (`status --porcelain`) foi trocada por uma que vê mais (`--ignored -uall`), e o erro de leitura continua segurando o clone.

## Gatilhos
Gatilhos: segredos e configuração (`.env` no clone apagado), controle do Forge que apaga pasta fora do sandbox (`bin/forge-fechar --limpar`).

## Achados
- A1 (recomendado) bin/forge-fechar:929 · não explorável: igual na base. O status não vê assume-unchanged, skip-worktree, core.worktree para outra pasta, `.git` dentro de pasta versionada, `.git` quebrado nem commit só no reflog: o clone sai (reproduzido). Exige config incomum do próprio dono da cópia. Cartão.
- A2 (recomendado) bin/forge-fechar:982 · não explorável: igual na base. O arquivo criado depois do status e antes do `rm -rf` se perde (reproduzido com git falso); só atinge quem ainda escreve no clone de branch já mesclada. Cartão: trocar o nome, reler e só então apagar, como o forge-copia limpar.

## Sondas

## Ataques pedidos no brief
Sondas em pasta temporária, com HOME e origin falsos, na base `bdc2e194` e no head. "Sai" é o clone apagado.

| Ataque | Base | Head |
|---|---|---|
| `.env` com segredo | sai | fica; o valor não aparece na saída e nenhum objeto é gravado no repositório |
| `.gitignore` que ignora a si mesmo; `core.excludesFile` | sai | fica |
| `status.showUntrackedFiles=no` com arquivo novo | sai | fica (o `-uall` vence a config) |
| Nome com quebra de linha que imita `!! .forge/run/x`; arquivo chamado `fim` | sai | fica (`-z` e o prefixo `!! ` em toda entrada) |
| `.forge` ou `.forge/run` como link | sai | fica; o alvo do link não é tocado |
| Repositório aninhado em pasta ignorada | sai | fica |
| Filtro do git (`filter.*.clean`) no ignorado | sai | fica; o comando do filtro não roda |
| Filtro do git no versionado, com o mesmo tamanho | fica | fica; o `git` do script neutraliza o filtro (`:160-187`) |
| `refs/replace` de árvore, para fingir que o arquivo foi enviado | fica | fica |
| Clone trocado por link antes do `rm -rf` | alvo intacto | alvo intacto |
| Arquivo criado entre a conferência e a remoção | sai | sai (A2) |
| `assume-unchanged`, `skip-worktree`, `core.worktree`, `.git` em pasta versionada ou quebrado, commit só no reflog | sai | sai (A1) |

O atributo de fim de linha está coberto por `test_atributo_text_do_clone_nao_muda_a_comparacao`: o hash é dos bytes do disco (`:927`, `--no-filters`).

## O que as exceções deixam sair
- **`.forge/run/`** (`:924`): estado dos hooks. Um repositório nu ou um link posto ali sai junto, como a exceção declara; do link sai só o link. O repositório aninhado comum fica (`:923`, barra final).
- **Bytecode** (`:925`): só o ignorado, em `__pycache__/` e de nome UTF-8, a mesma regra do `gerado` do `forge-copia`.
- **Conteúdo igual ao de um versionado no HEAD** (`:926-928`): o `preso_na_copia` exige que o HEAD esteja na origem ou nos heads mesclados, então o conteúdo não se perde. O blob que só existe em commit local segura o clone (`test_igual_a_um_commit_so_local_fica`, `test_igual_a_um_commit_local_ja_desfeito_fica`).

## Detalhe dos achados
- **A1** · severidade baixa · quem perde é quem marcou o arquivo ou mudou a config na própria cópia; ninguém de fora ganha nada. Correção mínima: segurar o clone se `ls-files -v` traz marca de `assume-unchanged` ou `skip-worktree`, se a raiz da árvore de trabalho não é a pasta do clone, se há `.git` abaixo da raiz, ou se o `rev-list` com `--reflog` acha commit fora da origem (o `forge-copia limpar` já lê o reflog). Esforço P. Dono: tech-lead.
- **A2** · severidade baixa · sem atacante: é corrida com o próprio dono da cópia. No `limpar_antigos` a janela só existe para clone sem mudança há 2 dias. Esforço M. Dono: tech-lead.
- **Custo:** cada bytecode e cada ignorado igual ao enviado abre processos. No ambiente de teste, 3000 bytecodes levaram 16,6 s (1,6 s na base), e 2000 ignorados iguais passaram de 60 s. Só atrasa a limpeza; não é achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do head (run 51394730170, `headSha` igual, `completed success`): suíte 1 a 10, passos, verificações longas, instalação, mutação das cinco specs do diff e catraca em `pass`. Pendente só `bateria (espera parecer)`, que espera este parecer.
- ci: 9886cf233e48ada1119cf321d32945f3410c3672 verde

Ferramentas: leitura do diff e 26 sondas locais. Não rodei localmente `tests/test_fechar_limpar_clone.py`; vale a execução do CI. Sem varredura de segredo nem de dependência: o diff não traz nenhum dos dois.
