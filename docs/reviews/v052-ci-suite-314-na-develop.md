---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-ci-suite-314-na-develop
commit: 6cf8e88c0d310cd7f321d2687115e7df04826f81
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, suíte no Python 3.14 a cada junção na develop (PR 2047, E900.1457)

- ci: 6cf8e88c0d310cd7f321d2687115e7df04826f81 verde

Lido: o diff inteiro contra a `develop` (`38a4e64fbbc09d3d2c5e852a84ab80b6f26a167b`), 9 arquivos, o `diario.yml` completo, o `obsoletas.yml` e a espera de CI do `bin/forge-fechar`.

## Achados
- A1 (recomendado) docs/protecao-de-branch.md:33 · o texto ainda diz que o `diario.yml` roda a suíte no 3.14 "uma vez por dia na `develop`"; com este PR ela roda também a cada PR mesclado. Atualizar a frase, como foi feito no comentário do `ci.yml`
- A2 (recomendado) .github/workflows/diario.yml:8 · o comentário lista a exceção do PR de fork, mas não a da junção feita com o token do próprio Actions, que não dispara outro workflow. Hoje nenhum workflow mescla; registrar o limite antes da mescla automática

## Parecer
**Aprovado.** A suíte no 3.14 passa a rodar em cada PR mesclado na `develop`, fora da espera da junção seguinte, e o Diário do dia continua igual.

afrouxamento real: não. O PR só acrescenta execução: a suíte no 3.14 já não rodava no PR antes dele, e a rodada do dia fica inteira. A asserção que proibia `pull_request` no Diário deu lugar a uma que aceita só o fechamento na `develop`. O rótulo já aplicado tem a decisão do dono de 2026-12-31 10:48, item 4.

### Roda na junção, sem segurar a seguinte?
Sim, pela leitura.

- O gatilho é `pull_request` do tipo `closed` com base `develop`, e o job exige `merged`. PR fechado sem junção pula tudo e não abre aviso.
- O `forge-fechar` espera só as execuções do evento `push` no topo da `develop`; esta é de `pull_request` e fica fora. As verificações dela aparecem no head do PR já mesclado, e não no commit de junção, que a promoção lê. O repositório só aceita junção por merge commit, então os dois commits são sempre diferentes.
- O `obsoletas.yml` só cancela execuções do `ci.yml`.
- Uma rodada de junção por vez: a que espera é trocada pela mais nova, cujo commit contém as anteriores. PR fechado sem junção e a rodada do dia têm grupos próprios.

### O Diário segue como era?
Sim. No agendamento e no disparo à mão, os três jobs rodam na `develop` e o aviso abre se qualquer um falhar. Mudou só o nome do grupo, de `diario` para `diario-dia`. Na junção, instalação e mutantes ficam pulados e isso não conta como quebra.

### O fechamento do PR cumpre a decisão, que diz push da develop?
Sim, no que ela pretende: todo código que entra na `develop` pelo fluxo é testado no 3.14 logo depois. O push literal faria o próximo merge esperar por essa suíte. Ficam de fora:

| Caso | Consequência |
|---|---|
| envio direto à `develop`, sem PR | só a rodada do dia; o fluxo já o proíbe |
| junção feita com o token do Actions | não dispara; hoje não existe, e a mescla automática precisa considerar isso (A2) |
| junção trocada na fila por outra mais nova | sem rodada própria; o código dela é testado na seguinte, e um vermelho não aponta sozinho qual das duas quebrou |
| PR de fork | roda, mas não abre o aviso; o vermelho fica na execução e na rodada do dia |

### As asserções mudadas e as 3 specs provam a mesma guarda?
| Item | Situação |
|---|---|
| `test_suite_partes.py`, gatilho | troca a proibição de qualquer `pull_request` pelo bloco exato do fechamento na `develop`; `pull_request_target` segue proibido, e `push` é barrado pelo teste novo |
| `test_suite_partes.py`, `ref: develop` | mais estrita: antes bastava existir, agora são exatamente 2, e a suíte tem de usar o commit da junção ou a `develop` |
| `test_suite_partes.py`, checkout por job | mesma conferência, com o `ref` esperado de cada job |
| spec CI-M10 | segue tirando o `ref` da suíte |
| spec CI-M2 | segue tirando o `always()` do aviso |
| spec M2 da matriz | segue subindo o prazo do job de 60 para 360 minutos |

As três e a spec nova, com 9 mutantes, estão verdes nos jobs de mutação do CI. O teste novo avalia as expressões do workflow por evento, em vez de só procurar texto.

### Testes e CI
- No head, nesta máquina: `test_ci_suite_314`, `FiacaoDoCI` de `test_suite_partes` e os três módulos do Diário, 44 testes, OK.
- CI do head verde: as 10 partes da suíte, a instalação, a catraca e as 4 specs de mutação. Fica pendente só o que espera parecer.

### Não verificado
- O gatilho e a troca de rodadas na fila só se provam no servidor, nas primeiras junções.
- Cada junção soma 5 jobs à fila de máquinas; o PR já traz o critério de reversão para isso.
