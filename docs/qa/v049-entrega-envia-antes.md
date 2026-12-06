---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-envia-antes
commit: 2de76ecc2ae67ba1d6f8dd5d117cf7eac2a74c9f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049, entrega envia antes (PR 1226, E1.526)

Diff testado (base `5a46ed6f`, head `2de76ecc`): só teste e fragmento de changelog, 16 linhas. Nenhum arquivo de produção mudou (`bin/`, `hooks/`, `.githooks/`, `tests/catraca.py` fora do diff), então não há linha de guarda mudada e nenhum mutante a declarar.

## CI
- ci: 2de76ecc2ae67ba1d6f8dd5d117cf7eac2a74c9f verde
- `gh pr checks 1226` (PR em rascunho, head igual ao `commit:`): todas as partes da suíte (1/10 a 10/10), `bateria (pareceres|passos|python 3.14|verificações longas|suíte verde, falta parecer)`, `catraca`, `catraca (conferência)`, instalação e teto de pulados verdes. Pendente só `bateria (espera parecer)`, por desenho: espera este parecer.

## Achados

## Critério → teste → resultado
O pedido não traz `CA-n` de produto; a obrigação é a da etapa E1.526 (PR 0 do ENTREGA-POR-BRANCH-RESTO): os testes que gravam a entrega conferida mandam antes a branch ao `origin` local, sem mudar o comportamento.
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Helper `Repositorio.enviar()` empurra a branch ao `origin` local (repositório nu, sem rede) | uso em `test_cumpriu_grava_uma_vez` e demais chamadores | n/a (só `origin` local; nenhuma rede) | passou |
| Todo caminho que grava `entrega conferida` envia antes (`Entrega`, `JanelaDaEntrega`, `JuncaoLimpa`, `CicloDo878`) | 8 pontos de chamada em `tests/test_selo_e_entrega.py` | ponta enviada = head da entrega | passou |
| Os 2 testes de `tests/test_conferida_por_branch.py` que gravam também enviam | `ConferidaDeOutroItem` (2 testes) | idem | passou |
| Sem mudança de comportamento da ferramenta | suíte afetada inteira igual ao verde da base | n/a | passou |

## Cenários e resultado real
- Afetados, rodados por mim na cópia própria no head `2de76ecc` (`FORGE_SUITE_PROCS=1 LC_ALL=C.UTF-8 python3 -m unittest tests.test_selo_e_entrega tests.test_conferida_por_branch`): `Ran 217 tests in 340.986s`, `OK`, zero pulados. A suíte inteira não foi rerrodada: vale o CI do mesmo sha acima.
- Bordas lidas no diff: o helper recebe `branch` com padrão `melhoria/x`, o mesmo nome que os chamadores passam a `entrega --branch`; cada chamada vem depois de `entregar()`/`gravar_app_de_novo()`/`juncao()`/`ciclo()` (o envio leva a ponta que será gravada, não a anterior) e antes do comando que grava. `git push -q origin <branch>:refs/heads/<branch>` não força nada (sem `--force`).

## Vermelho antes do verde
Não se aplica: o diff só ajusta a preparação dos testes e não adiciona regra nem corrige defeito; o código testado é idêntico na base e no head, então nenhum teste pode cair na base por causa dele (`forge-testes --vermelho` sairia 1, "nenhum prova"). A prova útil é a inversa, que o CI e a rodada acima dão: os testes seguem verdes com o envio presente. A razão de ser do envio (a gravação que passará a exigir a ponta enviada) é de outra etapa do pedido e terá o próprio vermelho.

## Mutação
Nenhum mutante: sem código de produção no diff (ver acima); mutação grande fica para o CI, conforme o brief.
