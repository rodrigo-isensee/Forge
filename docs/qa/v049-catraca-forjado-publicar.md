---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-forjado-publicar
commit: 4877e92cd298454b301bfc506bffd8f3d94742a9
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 · publicar o parecer antes de commitá-lo (E1.1198, PR 1365)

Head 4877e92c, diff `a77c177d..4877e92c`: quatro agentes de portão, a receita `skills/briefs-e-conferencia/envio-de-parecer.md` e um fragmento de changelog. Só texto, 0 linhas de código: sem mutante e sem vermelho antes do verde (nenhum teste novo).

## Achados
- A1 (bloqueante) skills/briefs-e-conferencia/envio-de-parecer.md:8 · o passo 2 recusa sempre numa cópia criada por `forge-copia clone`: o hook `autoria` grava no `.forge/run` da sessão e só aceita worktree do mesmo repositório (hooks/conformidade.py:3856), e o `publicar` lê o do clone (bin/forge-check:1519). "Recusado, não commite" trava o portão.

## Critério → teste → resultado
| Critério (PR 1365, "O que muda"; ADR 0019 CA3) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Os quatro agentes mandam publicar antes do commit | leitura do diff: `agents/{tech-lead,qa-engineer,security-engineer,devops-engineer}.md`, 1 linha cada, "depois de publicá-lo (`forge-check parecer publicar`)" | n/a | passou |
| O caminho que a receita manda (passo 2) é aceito | execução real de `forge-check parecer publicar .forge/pareceres/v049/qa.md` com este parecer (a saída vai no relatório) | `<tipo>` = `tipo:` do frontmatter (`review`, `qa`, `revisao-seguranca`, `revisao-devops`, as chaves de `PAPEL_DO_PARECER`) | passou no caminho (nenhuma recusa de caminho para `.forge/pareceres/v049/qa.md`), falhou no passo inteiro: recusa por autoria (A1) |
| O que a receita não manda é recusado | 8 sondas literais (abaixo), todas rc=1 com "nada gravado" | caminho fora de `.forge/pareceres/<pedido>/<tipo>.md`, pedido diferente, `<tipo>` fora da lista, extensão, `docs/`, fora da raiz, arquivo ausente | passou |
| Sem autoria do papel, recusa (a ordem Write antes de publicar importa) | sonda: arquivo no caminho certo criado por `cp` | autoria M9.1 | passou |
| Tirar o `git pull --rebase` dos agentes não afrouxa regra | `grep` em `agents/`, `skills/briefs-e-conferencia/`, `bin/forge-check:11134`, `hooks/conformidade.py:3460`: o passo segue em `envio-de-parecer.md` passo 4 e no `- envio:` do brief gerado; os quatro agentes ainda citam a receita; nada em `docs/regras/` nem `tests/config.json` mudou | regra com ID, invariantes | passou |
| Orçamento de instrução, citação por ID, clareza, neutralidade, caminhos do plugin | 103 testes (abaixo) | teto dos agentes | passou |
| Fragmento de changelog válido, versão intacta | `bin/forge-changelog conferir` | tipo fora da lista | passou |
| Renumeração dos passos da receita sem referência quebrada | `grep envio-de-parecer`: ninguém cita número de passo fora dos pareceres antigos | n/a | passou |

## Cenários e resultado real
Sondas de recusa (raiz: a cópia do QA; arquivo com o esqueleto de `forge-check parecer novo`, sem passar pelo Write quando não se diz o contrário):
- `.forge/pareceres/qa.md`, `.forge/pareceres/outro/qa.md` (pedido diferente do caminho), `.forge/pareceres/v049/foo.md`, `.forge/pareceres/v049/qa.txt`, `docs/qa/sonda.md`, `.forge/sonda.md`, `/etc/hostname`: `parecer publicar: recusado; nada gravado` e `use .forge/pareceres/<pedido>/<tipo>.md, com pedido: e tipo: iguais ao caminho`.
- `.forge/pareceres/v049/qa.md` criado por `cp` (caminho certo, sem Write): recusado, `autoria: sem registro de que o papel qa gravou este texto (M9.1)`.
- Caminho certo, gravado pelo Write (e por um Edit depois), cópia clone em `~/.forge-contrib/wt/`: `parecer publicar: recusado; nada gravado` e `autoria: sem registro de que o papel qa gravou este texto (M9.1) como o último de .forge/pareceres/v049/qa.md`. Causa: `git rev-parse --git-common-dir` é `.git` no clone e na sessão, mas são repositórios distintos; `raiz_do_parecer` devolve None (hooks/conformidade.py:3859), nenhum registro é gravado, e não existe `autoria.jsonl` em lugar algum. O PR não afirma que o passo foi rodado, e o critério de reversão dele (recusa legítima por causa do passo) já se cumpre por esta via. Contorno: só uma worktree do mesmo repositório da sessão, que o `forge-copia worktree` não criou no sandbox do QA (recusa do git ao criar a branch); a cópia do tech-lead neste pedido é worktree de outro clone, não do repositório da sessão.
- Por isso o parecer não foi publicado: não há status `parecer-qa` nem comentário para este head.

Testes locais (raiz da cópia): `python3 -m unittest tests.test_orcamento_instrucao tests.test_metricas_texto tests.test_modelos_citados tests.test_citacao tests.test_citacao_p2 tests.test_clareza tests.test_frontmatter_agentes tests.test_forge.Agentes tests.test_forge.Referencias tests.test_forge.Neutralidade tests.test_forge.AntiDuplicacao tests.test_forge.RegrasComId tests.test_forge.Orcamento tests.test_forge.Skills tests.test_metricas_portoes`: `Ran 103 tests ... OK`. `bin/forge-changelog conferir --base a77c177d98d143b89cf2d995b91c0e25d12e5136`: `ok: 1 fragmento(s) novo(s) em changelog.d/`.

Itens de PA-7 conferidos: AR-9 (limite antigo no texto): o texto novo não repete número de passo nem teto. Os demais tratam de código e hooks, que o diff não toca.

Correção sugerida (dono: `devops-engineer` ou `tech-lead`, que mexem em hook e `forge-check`): ou a receita diz que o passo exige worktree e manda o portão devolver o brief quando a cópia é clone, ou o hook `autoria` e o `publicar` passam a resolver o registro do clone. Qualquer das duas vale antes do PR-4 exigir a publicação.

Observação sem bloqueio: a receita só vale se `.forge/` estiver ignorado pelo git (está: `.gitignore:20`), pois o `git add` é por caminho explícito. O PR declara que nenhum portão rodou o passo ponta a ponta; este parecer foi a primeira execução do passo 2.

- ci: 4877e92cd298454b301bfc506bffd8f3d94742a9 verde
- suíte: bateria do CI no mesmo sha (`gh pr checks 1365`: tudo `pass`, salvo `bateria (espera parecer)` pendente, que espera este parecer) rc=0 módulos=103
