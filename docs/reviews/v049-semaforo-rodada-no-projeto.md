---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-rodada-no-projeto
commit: a66d6029bd391b2508ebb6599c41d7c96ee7eeba
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049, semáforo PR-1 (a rodada pega a vez na pasta de um projeto)

Etapa E1.1303, PR 1381, head a66d6029, base develop em e8136320. Diff: `hooks/pesado.py` (9 linhas, 1 de código: a condição de `principal`; o resto é docstring e comentário), `tests/test_semaforo_rodada.py` (classe `SemaforoNoProjeto`), a spec `tests/mutantes/v049-semaforo-rodada-no-projeto.json` e o fragmento em `changelog.d/`.

## CI
- ci: a66d6029bd391b2508ebb6599c41d7c96ee7eeba verde

`gh pr checks 1381` no head: suíte 1/10 a 10/10, instalação, passos, verificações longas, python 3.14, teto de pulados, árvore já provada e `catraca (conferência)` concluídos e verdes; pendente só `bateria (espera parecer)`, que espera este parecer.

## Checklist
1. Faz o pedido (E1.1286, PR-1 do desenho E1.1284): a condição de `hooks/pesado.py:476` vira `RODADA or pesado(...)`, as docstrings do módulo e de `evento_da_rodada` dizem que a rodada vale num projeto e no clone. Nada além: o PR-2, o PR-3 e o PR-4 do desenho ficam nas branches deles.
2. Nenhuma chamada comum passa a pegar a vez: `RODADA` é `sys.argv[1:] == ["--rodada"]` (`hooks/pesado.py:569`), e as quatro entradas de `hooks/hooks.json` (PreToolUse, PostToolUse e os demais) chamam `pesado.py` só com `-s -E`, sem argumento; quem passa `--rodada` são só `bin/forge-mutante:1598` e `bin/forge-testes:1438`. Com `--rodada`, a entrada é trocada pelo evento sintético de `evento_da_rodada`, então nem o stdin de quem chama decide. No clone do Forge o comportamento não muda: o comando sintético já casava com `PESADOS_DO_FORGE`.
3. Teste roda o hook real: `SemaforoNoProjeto.hook` chama `RAIZ/hooks/pesado.py` por subprocesso, com `cwd` num projeto (`.forge/versao`, sem `plugin.json`, `pesados` só com `npm test`), `HOME` e `FORGE_MAQUINA` em pasta temporária. Confere a vez no `pesado.json` do projeto e a chave do projeto no da máquina; o controle (ataque A5 do desenho) confere que `ls` sem `--rodada` não grava nem o do projeto nem o da máquina. Rodei só a classe nova: 2 testes, OK.
4. Mutantes: a spec declara uma troca por guarda mudada (tirar o `RODADA or`, que derruba o teste da rodada; trocar por `True or`, que derruba o controle). A guarda mudada é uma só linha, com os dois ramos cobertos por teste de comportamento.
5. Corte: segue a linha PR-1 do desenho E1.1284 (mesmos arquivos, mesma condição, mesmos dois testes); 1 linha de código, bem abaixo do teto H1.
6. Segurança: o `--rodada` já existia e não ganhou entrada nova; não há segredo nem caminho novo vindo de fora.
7. Commit único, Conventional Commits em português, com o ID da etapa; fragmento de changelog presente, `CHANGELOG.md` e versão intocados.

## Parecer
Aprovado no head a66d6029. O conserto é a menor mudança que o desenho pede, o filtro dos `pesados` continua valendo para todo PreToolUse e Post vindo do Claude Code, e os dois ramos da guarda têm teste com o hook real e mutante declarado. Não tenho achado. O ataque A6 do desenho (a rodada sob a vez da sessão-mãe num projeto) ficou como teste opcional e não entrou; o caminho `e_ancestral` já é coberto no clone pela classe existente.
