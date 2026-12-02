---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-nao-cancela-catraca
commit: fa1ee3f3f35601a002e8497da1a566381fca6933
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1442, volta do A2, Catraca sem cancelamento por concorrência)

Volta por delta. Delta lido (`forge-check parecer delta`): `9c17959d..fa1ee3f3`. No domínio estão `.github/workflows/catraca.yml:83-88` e o teste novo. Fora do domínio ficam os mutantes. A rodada anterior está no git (`6e27d322`).

O head fa1ee3f3 está sem CI: `gh pr checks 1141` responde "no checks reported" e a API não tem runs nem check-runs nesse sha. Por isso não há linha `ci:`. Este parecer aprova o conteúdo de segurança. O merge ainda depende do CI do head todo verde, e2e incluso.

Rodei localmente `tests.test_catraca_limpeza_nao_cancela` e `tests.test_catraca_rotulo_nao_cancela`: 19 testes, OK. Rodei `forge-mutante` sobre `tests/mutantes/v048-limpeza-nao-cancela-catraca.json`: M1 a M8 morreram.

## Gatilhos
Gatilhos: workflow de CI, check exigido da conformidade (catraca, rótulo do dono, ADR 0008)

## Achados

## Sondas

## Detalhe dos achados
**A2 da rodada anterior: corrigido.** Em `.github/workflows/catraca.yml:88`, o `select` agora também exige `.event == "pull_request"`, `.head_branch == env.HEAD_REF` e `.head_repository.full_name == env.HEAD_REPO`. Os valores vêm de `head.ref` e `head.repo.full_name` do evento (`:85-86`). Um PR de fork no mesmo sha tem outro repositório de origem. Por isso a run dele não conta mais, e o vermelho alheio do A2 sumiu.

Sem injeção: o ramo, que é entrada não confiável, entra só por `env:` e é lido dentro do jq por `env.`. Não há interpolação nem no shell nem na expressão. Conferi com o `gh` local que `--jq` enxerga `env`: `HEAD_REF=melhoria/x gh api … --jq 'env.HEAD_REF'` devolveu `"melhoria/x"`. Assim, o filtro não fica vazio por engano, o que reabriria o A1 calado. O teste `test_rodada_mais_nova_so_conta_a_do_mesmo_pr` e os mutantes M6 a M8 provam os três filtros.

Diferença da correção mínima: eu propus `head.repo.id` e o autor usou `full_name`. O `full_name` é único no momento, então ninguém o falsifica. O único efeito é para o dono do fork: se ele renomear o fork entre duas rodadas, a mais nova deixa de contar, e a janela do A1 volta para o PR dele. Isso não dá ganho a terceiro e é a mesma janela que já está aceita abaixo. Não abro achado.

**Cartão fora do delta (G1.2), premissa do A1.** No parecer anterior, a premissa sem prova era que a rodada nova aparece na listagem por `head_sha`. A sonda passiva a contradiz. A listagem `actions/workflows/catraca.yml/runs?head_sha=<sha>` voltou `total_count` 0 para runs existentes: `e8281338` (criada 3 min antes) e `59f47324` (25 min antes). Para runs vizinhas, voltou 1. Na prática, a busca por `head_sha` pode atrasar, e nesse intervalo o verde velho vale. Isso volta ao estado de antes do PR e não piora nada, porque a guarda final continua sendo o `forge-fechar`.

Cartão proposto ao `devops-engineer`: medir o atraso (com o roteiro em `$TMPDIR` que lê `total_count` dos últimos heads) e, se ele se confirmar, listar sem `head_sha` (`per_page=100`, por `created`) e filtrar o sha no jq. Esforço: P.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Seguem como resíduo inerente a janela de segundos entre a API e o agregador e a revogação feita depois da rodada verde, as duas descritas no parecer `6e27d322`.

Ferramentas usadas:
- leitura estática do delta;
- os testes locais;
- `forge-mutante`;
- leitura pela API das runs do `catraca.yml` e de `env` no `--jq` do `gh`.

Faltaram no ambiente o linter de workflow, o analisador de segurança de workflow, o varredor de segredos e o jq avulso (lacuna, sem instalação; R-CUSTO).
