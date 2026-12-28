---
tipo: qa
contrato: 1
pedido: release-0.51.0
branch: melhoria/release-0.51.0
commit: 1dff868d24aa99bd8509ee61fae140e1175b72ad
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-28
---
# QA: release-0.51.0 (leva contra a main)

**Aprovado.** Os 20 PRs juntos passam no CI do head, a seção 0.51.0 não promete o que não vi no código, e o projeto novo e a atualização da 0.50.9 funcionaram em cópia descartável. A volta foi ensaiada só pela troca de branch; os comandos `forge atualizar` e `forge voltar-versao` não foram ensaiados. Não achei perda de dados nem quebra para quem atualiza.

afrouxamento real: sim. O PR 1844 deixa o teste de orçamento de CPU dos hooks, que é controle da fábrica, aceitar custo que antes reprovava. Os hooks e o prazo deles não mudam.

- ci: 1dff868d24aa99bd8509ee61fae140e1175b72ad verde

Run 52363000286 (bateria) e a catraca do head revisado: tudo verde ou pulado, fora `bateria (espera parecer)`.

## Achados
- A1 (recomendado) bin/forge-copia:2348 · visto no código: `varrer --seco` não confere programa aberto na cópia; pode dizer que sairia uma cópia que o `--apagar` da 0.51.0 segura. Nada se perde; a lista em seco promete mais do que a limpeza faz.

## Regras afrouxadas na versão (contra a main)
| PR | O que afrouxa | Ordem do dono |
|---|---|---|
| #1844 | O teste de orçamento de CPU dos hooks não reprova mais o custo fixo ou linear entre 3 e 8 s, nem um quadrático pequeno em textos de mil palavras | aguarda a palavra do dono |

O corpo do PR 1905 declara esse item certo: o que afrouxa, que é só teste, e que a palavra do dono está pendente. No registro do pedido há a pergunta de 28/12 15:41 e nenhuma resposta. Os três pareceres do item declaram o mesmo. Não o tratei como aceito nem como falta.

`tests/catraca.py --modo regras --base origin/main` no head: cinco violações `R-CONFORMIDADE` (quatro arquivos protegidos, `catraca.yml` entre eles, e um teste com valor esperado trocado) e seis testes com valor esperado trocado, como o corpo do PR descreve. Nenhum `skip` novo; `tests/config.json` não muda.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E2.2-1: a leva contra a main, os 20 PRs juntos | CT-01 | vários PRs no mesmo arquivo | passou (CI) |
| E2.2-2: a seção 0.51.0 diz só o que foi entregue | CT-02 | promessa sem efeito | passou |
| E2.2-3: projeto novo | CT-03 | pasta vazia; sem versionar, em worktree | passou |
| E2.2-4: atualização da 0.50.9 | CT-04 | projeto gerado pela 0.50.9 | passou |
| E2.2-5: a volta | CT-05 | retorno à branch anterior | parcial |
| E2.2-6: falta algo para quem atualiza | CT-06 | chamadores e estado da versão anterior | passou |
| E2.2-7: o PR 1844 declarado certo no corpo | CT-07 | decisão pendente | passou |

## Cenários e resultado real
- CT-01: CI do head verde, com as 10 partes da suíte, a instalação e a mutação das specs do diff. `scripts/conferir-release.py --base origin/main`: base 0.50.9, release 0.51.0, sem fragmento pendente.
- CT-02: li a seção contra o diff de `bin/`, `hooks/`, do workflow e das skills. Os 20 PRs têm entrada (21 entradas); os avisos de quem atualiza (limpeza que segura cópia em uso, saída 4 do `forge-vigiar-ci`, recusas novas do `parecer publicar`) estão na própria seção.
- CT-03: `forge-init` do head em repositório vazio: 39 criados, `.forge/versao` 0.51.0. Com `--sem-versionar` numa worktree: 38 criados e as linhas no `info/exclude` do repositório.
- CT-04: projeto gerado pelo `forge-init` da 0.50.9; na `develop`, `forge-upgrade --simular` não grava; `forge-upgrade` cria `forge/upgrade-0.51.0` e muda só `.forge/versao`. Sem migração nem modelo novo. Na `main`, sem `develop`, ele recusa com o motivo.
- CT-05: de volta à `develop`, `.forge/versao` 0.50.9 e árvore limpa. O diff não traz formato de estado novo que a 0.50.9 precise ler.
- CT-06: num origin local descartável, o `forge-contador` das duas versões dá a mesma linha. `forge-copia clone` do head num projeto descartável cria a cópia, também em subpasta, e faz a união de blocos. Pela leitura do código, a casa das dependências da cópia direta fica no mesmo lugar de antes. O `forge-copia limpar` alcança a worktree de outro repositório que o brief novo manda limpar por ele.
- CT-07: tabela e texto do corpo conferidos com o pedido e com os três pareceres do item.

## Limites
- Não rodei suíte nem mutação (valem as do CI).
- `forge atualizar` e `forge voltar-versao` não foram ensaiados.
- `varrer --apagar` não rodou: no sandbox ele recusa por não abrir a trava. A guarda de cópia em uso vale pelos testes do CI.
- `varrer --seco` na pasta real de cópias não terminou em 500 s, nem no head nem na 0.50.9 (máquina carregada); sem comparação.
- Sessão real do Claude, atalho com tmux e o `gh` real do `forge-vigiar-ci` e do `forge-fechar --promover` não foram exercitados.
- Acessibilidade: não se aplica (ferramenta de terminal).
