---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-at2-catraca-outra-base
commit: b4631c85fde0f7dcd43fe0f5e806835257257492
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-17
---
# Review de segurança: v049, PR 1573 (E1.2646, cartão AT2-CATRACA-OUTRA-BASE)

Base `3137b49d494682a899d0184ea926c121f5ce405e`, head `b4631c85fde0f7dcd43fe0f5e806835257257492`. Li o diff inteiro: `bin/forge-fechar:1267-1293` e `:2755`, o fragmento de changelog, a spec `tests/mutantes/v049-at2-catraca-outra-base.json`, o falso de `gh` em `tests/test_fechar.py:127-153`, a classe `FecharCheckDeOutraRodada` (`tests/test_fechar_checks_do_head.py:133-176`) e `tests/test_forge_fechar.py:21`. O requisito vem do cartão proposto em `docs/security/v049-ci-bateria-dispatch-sem-parecer.md:40`: o caso de abuso CA2 e o 2.º PR fechado antes do merge.

## Gatilhos
Gatilhos: controles do Forge (o leitor dos checks exigidos antes do merge na develop), CI e workflow (leitura das rodadas por API)

## Resultado
- **Fecha:** a rodada de `workflow_dispatch` e a de `push` no mesmo sha. O filtro `.event == "pull_request"` em `bin/forge-fechar:1278` deixa a suíte delas fora do exigido. Também fecham a rodada de fork (`head_repository.id`) e a de workflow fora de `ci.yml` e `catraca.yml`. A entrada da leitura está validada: `pr_n` só com dígitos e `alvo` com caracteres de nome de ref (`:1277`); o sha já vem conferido do passo 2. O filtro só estreita o exigido, e a leitura que falha para sem merge (`:1279`). Vários números de suíte por linha passam pelo filtro de `:1289`: conferi localmente com o awk do sistema.
- **Não fecha:** o CA2 e o 2.º PR fechado, justamente o caso para o qual o cartão existe (A1). O campo `pull_requests[]` de uma rodada não diz qual PR a disparou. A plataforma o preenche com os PRs **abertos** cujo head (branch ou sha) bate com o da rodada, e a documentação da API avisa que eles "não indicam necessariamente" o PR que disparou a rodada. A S1 confirma que o campo é recalculado na hora da leitura: a rodada `pull_request` do PR 1568, já mesclado, volta com `pull_requests` vazio. Caminho: o autor abre o PR A (base develop). Na rodada dele, a catraca sai como `catraca (conferência verde, falta rótulo)`. Depois ele abre o PR B, da mesma branch e com base `z`. A rodada de B dá `catraca` verde, porque o diff contra `z` não toca nada protegido e não há rodada mais nova (`catraca.yml:91`). Por fim ele fecha B. Na leitura do passo 6, a rodada de B traz `pull_requests = [A, base develop]` e passa em `:1278`, e o `catraca` verde dela conta como o exigido. A mudança protegida entra sem o rótulo do dono. Severidade alta: fura a decisão do dono (`R-CONFORMIDADE`). Não sondei o ataque inteiro, porque a postura proíbe abrir PR no repositório do Forge.
- **O teste não pega:** o falso de `gh` devolve as suítes "provadas" sem modelar a regra do campo (`tests/test_fechar.py:133`, A2). O teste do CA2 (`tests/test_fechar_checks_do_head.py:150`) parte da premissa de que a rodada de B não lista A, e no GitHub ela lista.
- Suíte: o CI do head `b4631c85` (runs 50074456061 e 50074456606) está todo verde, inclusive e2e e a mutação da spec nova, fora `bateria`, que espera o parecer. Rodei localmente `tests/test_fechar_checks_do_head.py`: 18 testes OK.

## Achados
- A1 (bloqueante) bin/forge-fechar:1278 · O pull_requests[] da rodada lista os PRs abertos do mesmo head, não o que disparou (S1). Rodada do 2.º PR (base z, já fechado) lista o PR A com base develop e conta: o CA2 segue aberto. Recusar se outro PR, em qualquer estado, tem este sha.
- A2 (recomendado) tests/test_fechar.py:133 · O falso das rodadas devolve as suítes sem modelar o pull_requests[] (PRs abertos do mesmo head). Modele isso e acrescente o caso: rodada de outra base que lista o PR A e um 2.º PR fechado no mesmo sha; esperado: recusa.

## Sondas
- S1 · gh api 'repos/{owner}/{repo}/actions/runs?event=pull_request&per_page=40' (só leitura), run 50073133414, ci.yml disparado pelo PR 1568, já mesclado · espera: pull_requests fixo no PR que disparou (1568) · obtido: vazio; só as rodadas do PR aberto 1573 trazem 1573:develop

## Detalhe dos achados
- **A1.** Evidência: `bin/forge-fechar:1278`, com `any(.pull_requests[]?; .number == $pr_n and .base.ref == "$alvo")`. A S1 mostra que o campo não fica preso ao PR que disparou a rodada. Correção mínima: no passo 6 com `prova`, ler `repos/{owner}/{repo}/commits/$remoto_sha/pulls` (traz PRs abertos e fechados) e parar se aparecer qualquer número diferente de `pr_n`, porque a rodada desse outro PR fica no sha e o campo não a distingue. A falha é fechada e só trava o próprio PR. A mensagem tem de mandar refazer a entrega com head novo. No mesmo commit, o changelog (`changelog.d/v049-at2-catraca-outra-base.md:2`) e o comentário de `bin/forge-fechar:1267-1270` passam a dizer o que o filtro prova e o que a leitura dos PRs do sha cobre. Camada a mais, já proposta e fora deste diff: `branches: [develop, homolog, main]` no `pull_request` dos dois workflows, que reduz o caso a PR de outra base do fluxo. O envio do workflow é do dono. Esforço P. Dono: o autor do PR (`devops-engineer`).
- **A2.** Evidência: `tests/test_fechar.py:133`, onde a saída é o conteúdo de `suites`, sem relação com os PRs do head. Correção mínima: no falso, um estado com a lista de PRs do sha, aberto e fechado, para a leitura nova. Um teste em `FecharCheckDeOutraRodada` em que a suíte do `catraca` verde está "provada" pelo campo, mas o sha tem um 2.º PR fechado, deve dar recusa. Mais um mutante que retire a leitura nova. Esforço P. Dono: o autor do PR, com o `qa-engineer`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. A suíte inteira foi lida no CI do head (verde, fora `bateria`, que espera o parecer). Localmente rodei a classe nova e o arquivo dela. As leituras na API foram só de leitura (lista de rodadas e de PRs), sem abrir PR nem disparar rodada. Ausentes do PATH, sem instalar nada: `actionlint`, `zizmor` e `gitleaks`. O diff não toca workflow nem segredo.
