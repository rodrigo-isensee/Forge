---
tipo: qa
contrato: 1
pedido: release-0.50.7
branch: melhoria/release-0.50.7
commit: 05eccffafe1ee353c71ec7807eeb389898ebf177
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 4
data: 2026-12-25
---
# QA: release-0.50.7 (leva contra a main)

**Aprovado.** Neste head, projeto novo, atualização da 0.50.6 (com e sem filtro do git na config) e volta funcionaram. A recusa da atualização com filtro, vista na primeira marca, não se repete. A seção 0.50.7 do CHANGELOG tem só o que veio dos fragmentos.

afrouxamento real: sim (a versão contra a main; a marca contra a develop: não)

- ci: 05eccffafe1ee353c71ec7807eeb389898ebf177 verde

`gh pr checks 1775`: tudo pass ou skipping, fora `bateria (espera parecer)`. A mutação do diff (`tests/mutantes/release-0.50.7.json`) passou.

## Achados
- A1 (recomendado) CHANGELOG.md:95 · das ressalvas do conserto do filtro, a seção só traz a da data; a troca de mesmo tamanho no mesmo instante e a config com extensão do git para o filtro estão só no corpo do PR 1775. Pôr nas notas da release.
- A2 (recomendado) agents/qa-engineer.md:19 · os agentes de parecer mandam enviar, e a receita envio-de-parecer.md manda parar no commit para o envio único. Vale a linha do brief; alinhar os textos.
- A3 (recomendado) bin/forge-testes:1220 · só na fábrica e já na 0.50.6: o executor roda da árvore original, e módulo novo de bin/ é importado dali também na cópia da base; o teste novo sai como não prova.
- A4 (recomendado) bin/forge-testes:447 · só na fábrica: o aviso de busca da base que falhou diz só o código do git, sem o erro, e não mostra a causa.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E2.2-1: a leva julgada é a do head | CT-01 | código mudado depois do ensaio | passou |
| E2.2-2: a seção 0.50.7 diz só o que foi entregue | CT-02 | entrada sem origem ou perdida | passou |
| E2.2-3: projeto novo | CT-03 | com filtro na config | passou |
| E2.2-4: atualização da 0.50.6 | CT-04 a CT-06 | cópia recém-criada, data mudada, mudança real | passou |
| E2.2-5: a volta | CT-07 | atualização mesclada ou não | passou |
| E2.2-6: falta algo para quem atualiza | CT-08 | notas publicadas | ressalva: A1 |
| Regras afrouxadas declaradas | CT-09 | contra a main | passou |

## Cenários e resultado real
- CT-01: `git diff --stat 489e496f1 05eccffaf` mostra só os dois `plugin.json`, o `CHANGELOG.md`, `changelog.d/`, a spec de mutante e o parecer de review. Por isso o ensaio dos dez PRs (`docs/kanban/leva-0507-qa-2.md`, em 489e496f1) e a leitura antecipada (`docs/kanban/leva-0507-qa.md`, em d4b561793) seguem valendo para o código.
- CT-02: os 75 fragmentos de 489e496f1 somam 90 linhas, e a seção 0.50.7 tem 90 entradas; nenhuma falta e nenhuma sobra. `scripts/conferir-release.py --base origin/main`: base 0.50.6, release 0.50.7, sem fragmento pendente.
- CT-03 (repositórios e pasta de usuário descartáveis; filtro de mentira, que troca o conteúdo guardado): `forge-init` do head, sem filtro e com filtro `required`: 39 criados, versão 0.50.7, `forge-upgrade` "nada a fazer".
- CT-04 (projeto criado pela 0.50.6; sem filtro, filtro simples, `required` e atributo em `.git/info/attributes`): `--simular` e atualização saem 0 logo depois de gravar os arquivos; branch `forge/upgrade-0.50.7`, só `.forge/versao` muda, árvore limpa, arquivo e conteúdo guardado intactos, repetir diz "nada a fazer".
- CT-05: worktree nova com filtro `required`, 15 vezes: 0 nas 15.
- CT-06: só a data mudada: recusa (2), e sai 0 depois de `git status` (limite aceito no pedido). Mudança real de mesmo tamanho: recusa (2).
- CT-07 (sem e com filtro, atualização mesclada ou não): a conferência de não salvos do `forge atualizar` da 0.50.7 vem vazia; a volta sai 0, versão 0.50.6, árvore limpa; o `forge-upgrade` da 0.50.6 depois diz "nada a fazer". Feita por `criar_ponto` e `voltar_projeto`, sem o `main` dos comandos e sem a troca real do plugin.
- CT-08: sem passo novo para quem vem da 0.50.6: nenhuma migração, só `.forge/versao`. Pasta copiada ou restaurada cai no mesmo caso da data mudada, e `git status` resolve (ensaio dos dez PRs).
- CT-09: `tests/catraca.py --modo regras --base origin/main` sai 1, e acusa o mesmo que o corpo declara: sete arquivos protegidos, os dois trechos do `R-TETO`, o teste renomeado, dois testes com valor esperado trocado, os pulos de 41 para 43 e uma guarda sem mutante (`R-QA`).
- Testes locais: `tests.test_forge_check_git_em_lote`, `tests.test_pesos_teto` e `tests.test_atualizar_git_neutro`: 71, OK. `forge-check docs --base develop`: ok.

## Regras afrouxadas na versão (contra a main)
| PR | O que muda | Conferido por |
|---|---|---|
| #1710 | teto de leitura de pedido sobe para 2 MB até 10/01/2027 | CHANGELOG, corpo do PR 1775 |
| #1715 | `R-TETO`: tarefa pesada passa de uma de cada vez para pela carga e memória; a suíte inteira segue uma por vez | catraca, CHANGELOG |
| #1726 | o hook vigia avisa menos dentro de repositório aninhado registrado | CHANGELOG, corpo |
| #1729 (um ponto) | commit e push da área de controle não rodam os ganchos do git dela | corpo, leitura de review da primeira marca |
| #1737 (um ponto) | mudança não gravada dentro de submódulo vira aviso no `forge-testes` e no `forge-mutante` | CHANGELOG, corpo, `docs/kanban/leva-0507-seguranca-2.md` |

Os pontos do #1737 e do #1744 (guarda apagada sem mutante) têm a resposta do dono de 25/12 18:23, registrada no pedido.

## Limites
- Não rodado: suíte e mutação completas (só no CI), `forge atualizar` de ponta a ponta (pede a tag v0.50.7), sessão real do Claude com o plugin, abertura automática neste head (feita no ensaio dos dez PRs), filtro de arquivos grandes de verdade e projeto com submódulo de verdade.
- A permanência na 0.50.6 na abertura seguinte à volta segue sem prova.
- A ressalva da troca de mesmo tamanho no mesmo instante foi lida no corpo do PR, não reproduzida por mim.
- O corpo do PR 1775 ainda diz que o ponto do #1737 espera o dono; os corpos da promoção devem citar a resposta de 18:23, e o PR para a main pede `R-QA` no título, como o corpo descreve.
