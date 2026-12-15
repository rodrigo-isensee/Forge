---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-enviadas
commit: 402189ce22ee6ee30854aabcd9bf05e28d8f9d83
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (PR 1500, varrer --enviadas, revalidação E1.2341)

- ci: 402189ce22ee6ee30854aabcd9bf05e28d8f9d83 verde

Volta por delta da E1.2331. Delta lido: `forge-check parecer delta` sobre ae59b7f1..402189ce, sem o que veio da develop; no domínio só `bin/forge-copia` (docstring do topo, docstring de `enviada` e `:527`). A rodada anterior fica no git (c4fbe56c). CI do Revisar-sha (`gh pr checks 1500`): todos os checks concluídos e verdes, suíte 10/10, instalação e mutação inclusas; só `bateria (espera parecer)` pendente, à espera dos pareceres.

Gatilhos: remoção de pasta fora do sandbox, git sobre cópia que o agente escreve, rede e credencial do dono (ls-remote e gh), registro de estado fora do sandbox

## Estado dos achados anteriores
- A1 (bloqueante) bin/forge-copia:526 · fechado. `:527` troca `--branches` por `--exclude=refs/remotes/* --all` no clone, como a correção mínima pedia; o lado positivo do `rev-list` só cresce (`--all` contém `--branches`), então nenhuma cópia que antes ficava passa a sair. Teste: `Enviadas.test_commit_so_em_tag_ou_nota_local_fica` (a S1 com tag e nota).

## O que conferi no delta (sem achado novo)
- A S1 de novo, agora pelo teste novo: a classe `Enviadas` de `tests/test_forge_copia_varrer.py` roda verde à mão no Revisar-sha (14 testes, OK).
- Sondas minhas por cima, fora do teste do autor: commit guardado só por ref própria (`refs/guardado/x`) e só por `refs/stash`, com a ref remota velha e o ramo apagado no origin: `fica 'c-propria'` e `fica 'c-stash'`, commit fora dos ramos vivos. Todas as refs locais seguram, não só as duas do teste.
- O `--exclude` de fato tira a ref remota velha: clone com o HEAD num ramo vivo e uma ref remota de ramo apagado apontando para ele sai (`sairia 'c-sai'`); sem isso, nenhuma cópia sairia (falha segura, mas inútil).
- Na worktree o critério não mudou (só HEAD e o reflog dela). Ref quebrada faz o `rev-list` falhar e a cópia fica (`:528`, sem mudança).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: o delta do domínio, a classe `Enviadas` e três sondas em teste descartável. Lacuna: gitleaks, zizmor, actionlint, semgrep e osv-scanner fora do PATH (não instalo, `R-CUSTO`); o delta não toca workflow nem dependência.
