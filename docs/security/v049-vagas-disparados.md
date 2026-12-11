---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-vagas-disparados
commit: 068cad8f7c57669f11cf392fb822cc8c73e1e779
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v049-vagas-disparados (E1.1569, PR 1407), volta 1

A rodada anterior (reprovado no 4d4aacc2, A1) fica no git (commit bf20a8b2). Aqui, só o delta.

## Delta lido
`forge-check parecer delta`: intervalo `4d4aacc2..068cad8f`; no domínio só `bin/forge_disparados.py` (guarda nova em `:49-50` e as docstrings). Fora do domínio, lidos para conferir a correção: `tests/test_forge_disparados.py` (classe `Projeto`: S1 e T12 de projeto), `tests/mutantes/v049-vagas-disparados-2.json`, o fragmento do changelog.

Gatilhos: controle do Forge que decide o que conta como brief disparado (ataques 1 a 10 da seção 3 de `docs/arquitetura/v049-vagas-cheias-cortes.md`).

## Achados anteriores
- A1 (bloqueante): **corrigido**. `bin/forge_disparados.py:49-50` devolve None quando a raiz não é clone do Forge, antes de `arquivo_de_estado`; o git de `Hook.copia_principal` sai do caminho. `test_s1_worktree_de_projeto_com_git_falho_da_none` repete a sonda S1 (agora None) e `test_t12_projeto_sem_subprocesso_nem_socket_da_none` prova, com `subprocess.run`, `Popen` e `socket.socket` recusando, None na worktree e na cópia principal do projeto.

## A guarda contra raiz que se passa por clone do Forge
`e_clone_do_forge` (`hooks/_comum.py:82-85`) exige o manifesto do Forge **e** não ser projeto; `e_projeto` (`:66-69`) olha `.forge/versao` na raiz e na cópia de trabalho que a contém, além da marca da sessão (`projeto_marcado`, no diretório comum). Sondas locais (script em temporário, `_comum.git` devolvendo 128), todas None:
- projeto com `.forge/versao` e `.claude-plugin/plugin.json` de nome `forge` forjado;
- subpasta do projeto com o manifesto forjado (a cópia de trabalho acima é projeto);
- worktree de projeto com `.forge/versao` e o manifesto forjado;
- worktree sem `.forge/versao` e com o manifesto forjado, `.git` apontando para o comum sem o `gitdir` de volta (`diretorio_comum`, `hooks/_comum.py:170-193`, recusa).

O que sobra é uma pasta que não é projeto em lugar nenhum e tem o manifesto forjado: ela é lida como clone do Forge, no `<diretório comum>/forge/run/agentes.json`, o mesmo arquivo em que o hook `agentes` grava o estado dessa raiz (`fixar_estado_do_clone`, `hooks/agentes.py:1102-1113`). Escritor e leitor concordam, e quem forja o manifesto ali já escreve o próprio estado; não há ganho para o forjador. Sem achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 068cad8f verde (suíte 1-10, bateria pareceres, passos, python 3.14, verificações longas, catraca e conferência, instalação, teto de pulados, árvore já provada); só `bateria (espera parecer)` aguarda este parecer.
- ci: 068cad8f7c57669f11cf392fb822cc8c73e1e779 verde

Ferramentas: leitura do delta e das funções de `hooks/_comum.py` que a guarda usa, `tests.test_forge_disparados` local no 068cad8f (19 testes OK) e as quatro sondas acima. Sem varredura de segredo nem de dependência: o delta não traz segredo, dependência nem workflow.
