---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: 749a3d4ec8c83d944d8a6377935e91e6aa77fd6c
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: `git_lido` sem programa da config da cópia (PR 1689, E1.3606, volta 3)

**Reprovado**: o A5 está fechado nas quatro formas que tinham escapado. Sobra um caso, escrito neste delta: quando o processo roda num locale que não é UTF-8, como `pt_BR.ISO-8859-1`, o apelido da cópia com acento no nome ainda executa nas três leituras. O conserto são duas linhas e foi provado.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge_pareceres.py`, protegido), credenciais do usuário.

## Achados
- A6 (bloqueante) bin/forge_pareceres.py:404 · explorável: S1. O nome é lido em UTF-8 fixo, mas volta ao git na codificação do sistema. Em locale ISO-8859-1, `alias.é.command` é zerado com outros bytes e a isca executa; `hook.é.event` também sai trocado (S2). Leia em bytes e use `os.fsdecode`

## Sondas
- S1 · as três leituras, `LC_ALL=pt_BR.ISO-8859-1`, `origin` https que responde 401, global `credential.helper=!git 'é.command'`, cópia `[alias "é"] command=!isca` · espera: a isca não roda · obtido: a isca rodou nas três
- S2 · `git_lido rev-parse HEAD`, `LC_ALL=pt_BR.ISO-8859-1`, cópia `[hook "é"] event=reference-transaction` · espera: `--config-env` com os bytes c3 a9 do nome · obtido: o byte e9, outra chave

## Detalhe dos achados
**A6** · severidade baixa · esforço P · dono: `tech-lead` (autor).
- **Causa:** a linha 404 decodifica a saída em UTF-8, e o argumento `--config-env` da linha 408 é codificado pela codificação do sistema. Se as duas diferem, o git recebe o nome de uma chave que não existe, e a verdadeira segue valendo.
- **Caminho de ataque:** quem escreve na cópia grava um gancho ou um apelido com acento no nome; outro processo com mais acesso roda o Forge ali e executa o programa.
- **Precondição:** o locale desse processo é de um byte por letra. O atacante não o escolhe, e a estação e o CI usam UTF-8, onde nada executou; daí a severidade baixa. Pelo apelido, falta ainda um ajudante global que chame aquele nome. Pelo gancho, do git 2.54 em diante, não falta mais nada.
- **O que não provei:** a execução pelo gancho com acento. O git daqui é o 2.53.0, que não conhece esse gancho; a S2 prova só que o nome sai errado. No CI, com o git 2.56.1, o mutante que deixa de zerar o evento é barrado.
- **Por que bloqueia:** defeito provado, em arquivo protegido, contra o requisito do item, na linha que este delta escreveu. A base aceitava qualquer apelido, então não é regressão.

**Correção mínima:** na linha 404, tire `encoding` e `errors`, para ler em bytes; na linha 409, troque `filtros.stdout.split` por `os.fsdecode(filtros.stdout).split`. A ida e a volta usam então a mesma codificação, em qualquer locale. Numa cópia descartável com esse conserto, a isca não rodou na S1, o nome da S2 saiu com os bytes certos, e `GitLidoSemProgramaDaCopia` e `GitLidoSemFiltros` seguiram verdes (37 testes).

**Teste:** a S1 ou a S2 num processo filho com a codificação do sistema diferente de UTF-8, e um mutante que volte ao `encoding="utf-8"`. O locale ISO-8859-1 pode não existir no CI; o teste precisa criá-lo ou simular a codificação, sem ser pulado.

## Revalidação
Delta lido: `d327d4309..749a3d4ec`, no domínio só `bin/forge_pareceres.py`.

| Ponto | Estado |
|---|---|
| A5: ponto no nome, `;` colado, `!git <nome>` e variável do shell | Fechado nas três leituras, com teste e mutantes |
| A3, chaves `http.*` da cópia | Segue aberto, fora deste PR: ideia GIT-LIDO-HTTP-DA-COPIA-LEVA-CREDENCIAL |
| A4, `branch` iniciada por traço | Segue aberto, fora deste PR: ideia PARECER-BRANCH-COM-TRACO |

- **Sobra outra forma de apelido que execute?** Em UTF-8, não achei nenhuma. Sondei 24 configurações nas três leituras, e a isca não rodou: as quatro do A5, maiúscula, seção na forma antiga, sinal de igual, aspa, espaço, barra invertida, acento, byte solto e subseção vazia no nome, chave repetida, cadeia de apelidos, `include`, três formas de `includeIf`, config por worktree, comando retirado do git, correção automática, chave sem valor e 3.000 apelidos. Em 21 delas o git puro, como controle, executou a isca. As outras três (`includeIf` por branch, config por worktree e chave sem valor) não executam nem no git puro 2.53.0 e provam pouco. Fora do UTF-8, sobra o A6.
- **Legítimos:** com apelidos comuns na cópia, `ls-remote`, `fetch` e `remote get-url` respondem, e o ajudante global do usuário também.
- **Gancho da config:** zerar o evento é acréscimo correto do autor. A prova de execução é a do CI.

**Afrouxamento real: não.** O delta só acrescenta restrição.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head, com o git 2.56.1: suíte (10 partes) e mutação das três specs verdes, com os cinco mutantes novos barrados; faltam só `bateria` e `catraca`, que esperam parecer e rótulo. As sondas usaram repositórios e HOME temporários, servidor local e isca que só cria um arquivo. A troca da config entre a leitura dos nomes e o comando segue fora desta fatia, como o corpo do PR declara. Sem varredura de segredo nesta volta.
- ci: 749a3d4ec8c83d944d8a6377935e91e6aa77fd6c verde
