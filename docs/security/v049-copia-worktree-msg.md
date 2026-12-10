---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-worktree-msg
commit: 42f26450ef8962baeec1edc1e8daf8fa0542cb52
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049, PR 1327 (I-247, mensagem do forge-copia worktree)

Rodada 1 (E1.1005), passada única sobre `cb5bf17b8709fd6fa288628e0e19d76984146de2..42f26450ef8962baeec1edc1e8daf8fa0542cb52` (5 arquivos, 108+/2-: `bin/forge-copia`, `bin/forge-testes`, `changelog.d/v049-copia-worktree-msg.md`, `tests/mutantes/v049-copia-worktree-msg.json`, `tests/test_forge_copia_worktree_msg.py`). Revisão estática numa cópia própria (`forge-copia clone ... --revisao`), sem rede além do `git fetch` e do `gh`.

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA` (o delta não toca `hooks/`, `docs/regras/`, `tests/catraca.py`, `tests/config.json`, `.github/`, segredo nem dependência); parecer pedido pelo brief porque `bin/forge-copia` escreve refs do git.

## Detalhe dos achados
Sem achado. O que foi conferido:

- `bin/forge-copia:248-254`: a mudança só escolhe a mensagem depois que o `update-ref` de criação já falhou; o ramo novo chama `existe(".", ref)` (`bin/forge-copia:183-184`, `rev-parse --verify -q`, só leitura) e sai 1 nos dois ramos, antes do `worktree add` e antes do `update-ref -d`. Nenhuma escrita nova, nenhum caminho novo para apagar branch: a remoção (`bin/forge-copia:257`) continua só depois de criar a branch e o `worktree add` falhar, e com o valor antigo `sha` (não apaga a que andou).
- Corrida (outro processo cria a branch entre a falha do `update-ref` e o `existe`): cai na mensagem de "já existe", que é verdadeira; rc 1, nada apagado. Sem ganho para um atacante: o efeito é só texto no stderr.
- O nome da branch no texto novo já saía na mensagem antiga; nenhuma superfície nova de entrada. O conselho de usar `forge-copia clone` leva ao caminho que já tira as variáveis de credencial do ambiente (`env_sem_credencial`, `bin/forge-copia:262`).
- Teste `tests/test_forge_copia_worktree_msg.py`: roda o script com `python3 -I`, `HOME` e config do git temporários, e um shim de git num diretório temporário que só recusa `update-ref -m`; confere rc 1, o texto, e que refs, status e worktrees ficam iguais (nada criado nem apagado). Rodado localmente: `Ran 2 tests ... OK`. Os mutantes de `tests/mutantes/v049-copia-worktree-msg.json` trocam a condição de `bin/forge-copia:249` por constante verdadeira e falsa, um morto por cada teste.
- `bin/forge-testes:232`: o MAPA de `bin/forge-copia` ganha `test_forge_copia_worktree_msg`. Conflito com o PR 1325 (`melhoria/v049-testes-corte-barato`): o diff dele em `bin/forge-testes` não toca a linha do `forge-copia` e `git merge-tree --write-tree` do head deste PR com o dele sai limpo (árvore `65e5297c`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `unittest` do teste novo, `git merge-tree`, `gh pr checks`. Sem varredura de segredos nem SAST: o delta não traz segredo, dependência nem workflow. CI do head: todos os checks verdes, salvo `bateria (espera parecer)`, que aguarda este parecer.
