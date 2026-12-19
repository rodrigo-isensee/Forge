---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.3
branch: melhoria/marca-0.50.3
commit: 1fb0dbb527740ccac1ffe22fe1202374664fbed6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-19
---
# Review de segurança: release-0.50.3 (E2.9, leva contra a main, volta 1 da marca)

Leva `origin/main..1fb0dbb5` (PR 1605, branch `melhoria/marca-0.50.3`): os 24 PRs já na develop até 02bf98c0 (1573, 1578 a 1600) e a marca. A marca é 1128fc98 (versão nos dois `plugin.json` e `CHANGELOG.md`), fdcf3b71 (`tests/pesos-d4.json`) e, nesta volta, 1fb0dbb5. O diff tem 220 arquivos. Fora de `docs/`, `tests/` e `changelog.d/`, são 21. Nada foi apagado, e `tests/config.json` e `docs/regras/` não mudaram. A marca não tem linha de código.

Gatilhos: controles-do-forge (hook conformidade, selo do brief, entrega, AQ do parecer, catraca, lista fechada dos pareceres), CI e workflow (`ci.yml` selo `suíte inteira`, `diario.yml`), mescla automática (`forge-fechar --disparo`, C1 a C4), credencial (`jarvis-forge` e GH_TOKEN), atualização do plugin (`forge-atualizar`, `forge-init`, `forge_sempre_atual`), apagamento de cópia (`forge-copia limpar` e `varrer --apagar`), regras afrouxadas.

- ci: 1fb0dbb527740ccac1ffe22fe1202374664fbed6 verde

O run 50537077949 (suíte 10/10, baterias, instalação, mutação das specs) e o run 50537130442 (catraca) passaram. Só falta `bateria (espera parecer)`, que depende dos pareceres.

## Achados
- A1 (recomendado) bin/forge-copia:672 · não explorável: o limpar (PR 1600) perdeu a recusa do git worktree remove sem --force e não confere a sujeira de novo depois do rename (:712), ao contrário do varrer (:1076, A5). A escrita feita na janela se perde. Não há atacante, só perda de dado de um item já acabado. Vai a cartão.

## Sondas

## O que li nesta volta
- Delta `fdcf3b71..1fb0dbb5`: `tests/pesos-d4.json:86-88` divide `test_conferencia_dois_pedidos` (255,7 s) em três chaves (97,4 + 53,5 + 104,8 s, a mesma soma). `docs/engineering/achados-recorrentes.md` ganha o AR-16, e `docs/qa/release-0.50.3.md` é o parecer de QA. É só dado de agenda do CI e documentação, sem caminho de execução. Rodei `tests.test_pesos_teto` no head: 2 testes, OK. A maior chave é `test_hooks`, com 224,1 s, abaixo do teto de 225 s.
- Leva, já lida no texto anterior, que não foi publicado. Cada PR tem parecer de segurança próprio, `aprovado`, com `commit:` ancestral do head. Os 19 arquivos de código estão no head iguais ao `commit:` do parecer do último PR que os tocou. Nos merges, não há resolução à mão fora de `docs/`, salvo `bin/forge-testes:182` (1589). A varredura de segredos nas linhas acrescentadas não achou nada. O `jarvis-forge` (1590) passa o token só ao claude, por prefixo de ambiente. O `ci.yml` (1583) só aperta (`scripts/arvore-testada.py:228-239`). O `diario.yml` (1593) só muda a divisão das fatias. Permissões e SHAs das ações não mudaram.

## Afrouxamento
Afrouxamento real: sim

| PR | Regra | Rótulo | Afrouxamento real | Leitura |
|---|---|---|---|---|
| 1578 | entrega (troca de veredito) | sim | sim | As versões do próprio arquivo antes do parecer trazido P deixam de contar. O motivo está no título. |
| 1581 | R-CONFORMIDADE, R-BRIEF corte M16 | sim | sim | A etapa de outro papel acrescentada depois do `gerar` vai para o Fora. Coberto pela DECISÃO DO DONO de 16/12 10:17. |
| 1589 | Histórico (parecer conferido) | sim | sim | Aceita a linha com sha de blob pela correção posterior, que antes era recusada. Fica restrito ao blob que o commit C grava no próprio diff. |
| 1591 | teste do `git worktree remove` sem `--force` (varrer) | sim | sim | A recusa do git sai. Fica compensada pela conferência depois do rename (`bin/forge-copia:1076`, A5). |
| 1600 | mesma recusa, no `limpar` | **não** | sim | Sem compensação: é o A1. O rótulo está pedido ao dono no corpo do PR 1605. |
| 1579, 1583 | R-CONFORMIDADE, R-QA | sim | não (apertam) | 1579: recusa na hora a linha `DECISÃO DO DONO` à mão (`hooks/conformidade.py:1904-1925`) e falha fechada. 1583: o selo passa a ser exigido sempre. |
| 1582, 1593, 1597 | pareceres, diário, lista fechada | sim | não | Só acrescentam recusa ou mudam a divisão sem tirar spec. |

O corpo do PR 1605 traz a mesma tabela. O PR 1605 não tem o rótulo e não afrouxa nada.

## Detalhe dos achados
- A1, severidade baixa. A cópia é a do item que acabou, limpa e com tudo na origem (`bin/forge-copia:654-662`). O que se perde é só a escrita de outro processo entre a conferência (`:672`) e o rename (`:712`). Correção mínima: depois do rename e da marca (`:713`), chamar `sujeira` na pasta movida, como o `remover` do varrer (`:1076`); se sujou, ela volta ao nome. Cartão C-LIMPAR-SUJEIRA-POS-RENAME, esforço P, dono `tech-lead`. Ele entra no corte 2 do WORKTREE-REMOVE-LIMPAR-E-FECHAR.

## Fora do diff e anterior à leva
- O A1 do parecer do PR 1582 (`tests/catraca.py:1446`, o terceiro leitor) segue no cartão C8-REPLAY-TERCEIRO-LEITOR (G1.2). A leva não o piora.
- O A1 do parecer da 0.50.2 (`ci.yml`, citar o RB2) segue no cartão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git, gh (só leitura) e os testes citados. A ferramenta de segredos, a de dependências, o SAST e os linters de workflow não estão no PATH. É uma lacuna, que os passos do CI cobrem (`bateria (passos)` verde no run 50537077949).
