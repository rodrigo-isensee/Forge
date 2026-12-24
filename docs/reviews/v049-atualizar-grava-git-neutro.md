---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-grava-git-neutro
commit: 82bd37045d4469d3674f55b0235479c8157907a7
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049, a volta de versão com submódulo em outro commit (PR 1738, E1.3935 e E1.3944)

Delta lido: de 69054f293947e8c1cd986c7ffcb0b9f4acd9ce26 a 82bd37045d4469d3674f55b0235479c8157907a7. O resto do PR já tinha parecer aprovado.

## Achados
- A4 (bloqueante) tests/test_atualizar_grava_git_neutro.py:354 · O job de mutação da spec `-2.json` está vermelho. O teste do filtro não prova a guarda `nome in registrados` (bin/forge_versoes.py:592): o `git status` da função regrava o índice e `a.dat` some antes de o `estado` ler (reproduzido, S1).
- A5 (bloqueante) bin/forge-voltar-versao:74 · Regressão reproduzida (S2): se o `git add` da linha 73 falha, o índice fica igual e a volta diz que os arquivos já estão como eram, com saída 0, sem registrar nada. Antes avisava e saía 1. Conferir o código do `add`.
- A6 (recomendado) bin/forge-voltar-versao:112 · Ao concluir com submódulo em outro commit, a volta não diz qual ficou assim nem como voltar ao registrado; a ajuda também não fala de submódulo. Repetir a linha de aviso que o `forge-upgrade` já dá.

## Sondas
- S1 · montagem do teste do filtro, espiando o `estado` chamado dentro da função · espera: `a.dat` e `sub` na lista, para a guarda decidir · obtido: só `sub`; com `GIT_OPTIONAL_LOCKS=0` no ambiente, `a.dat` e `sub`
- S2 · upgrade já mesclado, com a trava do índice presente a partir do `git add` da volta · espera: saída 1 e aviso, como em 69054f293 · obtido: saída 0, "já estão como eram"; na pasta 0.0.0, no commit 0.0.1

## Parecer
Reprovado, por A4 e A5. O defeito que a segurança apontou está corrigido: o upgrade seguido da volta conclui com o submódulo em outro commit, e a pasta dele não é tocada.

CI lido com `gh pr checks 1738`: a suíte passou nas 10 partes; a mutação da spec `-2.json` falhou e as outras specs do diff passaram.

afrouxamento real: não. A volta deixa de recusar um único caso, o submódulo registrado que só está em outro commit, que concluía antes deste PR. Passa a recusar quando o git não consegue ler o estado. Nenhum teste nem limiar saiu; a guarda isenta na spec `-3.json` mudou de arquivo, com mutantes próprios.

**A4.** O log do job não foi lido e o mutante não rodou aqui. A identificação vem da leitura dos oito mutantes da spec e da S1: sem a guarda, o resultado do teste é o mesmo, porque o arquivo filtrado não chega a ela. O código está certo; falta a prova. Correção sugerida: rodar a volta desse teste com `GIT_OPTIONAL_LOCKS=0`, para o índice não ser regravado, e conferir a spec no CI.

**A5.** O ponto de retorno também é marcado como usado, então a pessoa não recebe nova chance nem aviso. Correção sugerida: se o `add` falhar, cair na mensagem que já existe ("Não consegui registrar a volta"), com saída 1, teste do ramo de falha e mutante.

## Perguntas do brief
- **O texto dos comandos diz que os submódulos ficam como estão?** Em parte. O `forge-upgrade` avisa no fim. O `forge voltar-versao` não diz nada (A6), e o `forge atualizar` ainda não repassa o aviso, como o parecer anterior recomendou.
- **Há afrouxamento real?** Não, pelo motivo acima.

## O que foi conferido
- Só o ponteiro passa: arquivo mudado ou novo, repositório não registrado, submódulo mudado por dentro, já no índice ou retirado dele seguem recusados. Falha de leitura para antes da troca do plugin.
- O `ignore` de submódulo na config do projeto não abre caso novo: com `all`, a leitura antiga também não via; com `dirty` e `untracked`, a mudança por dentro é recusada.
- Volta de upgrade já mesclado, sem falha do git: o registro leva só `.forge/versao`, a `develop` fica intacta e o submódulo segue pendente como estava.
- Guardas do delta conferidas à mão: cada uma tem mutante declarado, e só a de A4 fica sem teste que a derrube. A falha do `add` (A5) não tem guarda.
- Teste do diff rodado aqui: `tests.test_atualizar_grava_git_neutro`, 23 testes, verdes, no git 2.53.0.
- Tamanho: 129 linhas em `bin/`, como o PR declara, dentro do teto.
- Segurança: parecer próprio do `security-engineer`, em paralelo.
