---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-r-teto-texto-do-semaforo
commit: f8992778f433e93549e6a1d24d8eef64e82d066f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049 (E1.3806), PR 1715, texto da R-TETO sobre as tarefas pesadas

Diff `8cf4145d..f8992778`: `docs/regras/R-TETO.md` (1 linha), `tests/config.json` (2 trechos protegidos trocados) e o fragmento de changelog. Nenhum código. O QA não é o autor.

- ci: f8992778f433e93549e6a1d24d8eef64e82d066f verde
  - Runs 51563192653 (CI, com as 10 partes da suíte executadas) e 51563192840 (Catraca), `success`. Pendentes no PR só `bateria (espera parecer)` e `catraca (espera rótulo)`.

afrouxamento real: sim. Nenhum hook, número ou limite muda, mas a regra protegida deixa de escrever "uma de cada vez", inclusive no caso que nenhum hook cobra (mesma sessão e mesmo agente). A decisão do dono de 2026-12-05 13:34, item "P2 (a)", pede o alinhamento; o rótulo é do dono e não está no PR.

## Achados
- A1 (recomendado) docs/regras/R-TETO.md:16 · "pela carga e memória" só descreve a disputa entre projetos. No mesmo projeto, outro agente espera com a máquina folgada, e o mesmo agente é admitido com ela carregada. Sugestão: "1 por projeto; entre projetos, pela carga e memória".
- A2 (recomendado) docs/regras/R-TETO.md:16 · "Suíte inteira: uma por vez" é obrigação que o semáforo só garante dentro do projeto; na máquina, quem serializa a suíte do Forge é a trava do `pre-push`. Vale dizer "por projeto" quando houver orçamento de texto.

## Cada frase nova contra o comportamento medido
Medida com o `hooks/pesado.py` do head, projetos de brinquedo, pasta da máquina e `/proc` simulados (4 núcleos; folgada: carga 0,1 e 32 GB; carregada: carga 40; sem memória: 1 GB). Espera encurtada para 1 s.

| Caso (a 2ª tarefa, com a 1ª em andamento) | Resultado |
|---|---|
| mesmo projeto, outro agente, máquina folgada | esperou; vencido o prazo, seguiu sem a vez com aviso |
| mesmo projeto, mesmo agente, folgada | admitida na hora |
| mesmo projeto, mesmo agente, carga 10 por núcleo | admitida na hora |
| outro projeto, folgada | admitida na hora |
| outro projeto, carga alta | esperou, depois aviso |
| outro projeto, 1 GB livre | esperou, depois aviso |
| outro projeto, admissão há menos de 15 s | esperou, depois aviso |
| suíte inteira em dois clones separados do Forge, pelo `discover` | as duas admitidas |
| `forge-mutante` no mesmo clone, outro agente | recusado no prazo |

- **"tarefas pesadas pela carga e memória":** confere entre projetos. Dentro do projeto é incompleta (A1): a carga e a memória não entram na decisão entre dois agentes dele, e a primeira tarefa de um projeto sozinho é admitida com a máquina carregada.
- **"em fila":** confere. Há fila e espera; vencido o prazo, a tarefa comum segue com aviso e o mutante recusa. O texto antigo já dizia o mesmo.
- **"Suíte inteira: uma por vez":** mesmo sentido da frase antiga. Como obrigação está certa; como descrição do semáforo, só vale por projeto (A2).

Julgamento: omissão, não bloqueio. Para outra sessão ou agente o hook é mais estrito que o texto, e quem ler a regra espera na fila. O caso em que só o texto segurava (mesma sessão, `docs/hooks.md`) é o custo do afrouxamento e vai no cartão do A1.

## Os testes dos dois trechos removidos seguem provando algo?
Provam a presença do texto novo, não o comportamento.
- **Vermelho:** com a `R-TETO` da base numa cópia do head, `RegrasInviolaveis.test_trechos_obrigatorios` cai em 2 subtestes, exatamente os dois trechos novos. No head, verde.
- `forge-testes --vermelho 8cf4145d --modulos test_forge` venceu o prazo de 590 s daqui sem veredito (`rc=124`); a prova acima é a execução manual do mesmo teste.
- **Mutação do texto:** 4 de 4 derrubam o trecho (volta do texto antigo, sem "em fila", sem a frase da suíte, suíte "em paralelo"). Um acréscimo que desminta a frase passa, limite de trava por presença.
- **O que deixou de ser protegido:** nenhum trecho cobra mais "uma de cada vez". O comportamento de fila segue coberto pelos testes de código (`tests/test_pesado_fila.py`, `tests/test_semaforo_carga.py`), que o diff não toca. Nenhum teste exige que o mesmo agente seja barrado, e o hook não o barra.

Sem linha de guarda no diff: não há mutante a declarar.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: o texto diz o que o semáforo faz (E1.3673) | medida com máquina simulada | mesmo projeto e entre projetos; carga, memória, intervalo | passou com ressalva (A1, A2) |
| CA-2: os trechos protegidos cobram o texto novo | `RegrasInviolaveis`, vermelho e mutação | trecho ausente ou trocado | passou |
| CA-3: nenhum hook, número ou limite muda | `git diff --stat` do intervalo | n/a | passou |

## Cenários e resultado real
- `RegrasInviolaveis`, `RegrasComId`, `test_pesado_livre`, `test_pesado_fila`, `test_semaforo_carga`: `Ran 32 tests`, `OK`.
- `Orcamento`, `AntiDuplicacao`, `Neutralidade`: `Ran 7 tests`, `OK`.
- `forge-check docs --base develop`: `docs: ok`.
- Acessibilidade e E2E: não se aplicam (sem tela).

## Sobre os outros pareceres
- Os recomendados do review e da segurança sobre os arquivos que ainda resumem a regra ficam com eles. Ressalva: "pesado um por vez", na skill de trabalho em paralelo, confere com o medido entre agentes do mesmo projeto.
