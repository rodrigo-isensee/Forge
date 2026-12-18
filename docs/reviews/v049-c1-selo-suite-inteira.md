---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-c1-selo-suite-inteira
commit: 5d75e5b711c33c16f00a104b88debc7303d241de
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 · corte C1, o --do-pr só prova a develop com o selo suíte inteira (PR 1583, E1.2812, 1.ª rodada)

## Achados
- A1 (recomendado) scripts/arvore-testada.py:167 · o comentário E14.839 ainda diz que a árvore igual "prova como antes" e cita o passo pelo nome antigo; depois do C1 os dois caminhos exigem o selo `suíte inteira, …`. Atualizar o comentário.
- A2 (recomendado) scripts/arvore-testada.py:178 · a mensagem final e a 1.ª linha do docstring (:197) ainda descrevem a prova só pela bateria verde; o selo passou a ser exigido. Citar o selo nas duas.
- A3 (recomendado) tests/test_arvore_testada.py:352 · o docstring do ajudante `selo` cita o nome antigo `árvore testada <árvore>`; o corpo já usa a constante. Trocar pelo nome da constante.
- A4 (recomendado) tests/mutantes/v048-mutante-selo-arvore.json:162 · o campo `guarda` do mutante da mensagem ainda diz "só diz selada quando houve selo"; a mensagem agora é fixa. Reescrever a descrição.

## Sondas

## Parecer
**Aprovado.** Diff inteiro contra a develop (base `39dd2bda`, 7 commits, 9 arquivos). Código fora testes e docs: `.github/workflows/ci.yml` +12/-4 e `scripts/arvore-testada.py` +17/-16, abaixo do teto H1, com um comportamento só.

**afrouxamento real: não.** O PR endurece. O selo passa a ser exigido nos dois caminhos (antes, só com a árvore do head diferente). O nome é por igualdade exata, sem o antigo. As duas conferências de ancestralidade seguem com a árvore igual. O rótulo `afrouxa-regra` e o `R-QA` do título vêm da leitura mecânica da catraca: `ci.yml` e `arvore-testada.py` são controles (R-CONFORMIDADE) e a guarda `if selo:` saiu. Ela saiu porque o corpo dela ficou incondicional, não por relaxar algo.

**Referência do brief.** O brief manda revisar contra `staging/arq-selo-paralelo/desenho.md` e a lista S7-S19/L1-L10 de `staging/seg-selo-paralelo-c1/ataques.md`. Os dois tratam de outro corte C1, o selo de brief em `bin/forge-check`, que este diff não toca, então nenhum desses itens alcança o diff. Revisei contra o C1 que este PR implementa: `staging/arq-trilhas-ci-rapida/desenho.md` (R-D3-1, S1) e `staging/seg-trilhas-ci-rapida/ataques.md` (C1.1 a C1.8).

Contra o C1 do desenho de trilhas e a lista da segurança:
- **S1-a e C1.4:** `bateria_do_run_do_pr` agora confere o job do selo e o passo nos dois caminhos. O teste dos 16 casos roda com a árvore do head diferente e igual. O teste do caminho de árvore igual agora espera reprova sem selo. Os três "valor esperado trocado" que a catraca lista (`test_e14_839_head_de_arvore_diferente…`, `test_e14_839_sem_selo…` e `FiacaoDoCI.test_e14_839_selo…`) seguem o novo nome ou o laço dos dois caminhos e não afrouxam nada. Conferido.
- **C1.2:** há uma saída única, `modo`, com igualdade positiva no `if:` do selo. Um valor fora de `inteira|afetados` reprova o job `arvore`. Hoje o valor é fixo (`inteira`) e o ramo de falha só tem teste de texto: no `ci.yml` o repositório só prova por texto, e o mutante do `case` morre nesse teste.
- **C1.3 e C1.6:** `NOME_DO_SELO` mudou, o passo antigo saiu do `ci.yml` e não há transição. O teste lê o nome do passo no `ci.yml` e o confere byte a byte contra a constante importada. A grafia em NFD, o espaço duplo e a maiúscula reprovam. No run do head (50209471987), o passo saiu `suíte inteira, árvore testada 3ca182df…=success`, e o nome casa ao vivo.
- **C1.5:** com a árvore igual, as duas ancestralidades seguem. O parâmetro novo `ancestral` substitui o reuso de `selo`, com o padrão `True` (falha fechada). Um mutante cobre cada conferência.
- **C1.1 e C1.7:** estão fora do PR, e isso é dito no corpo. O C1.1 é bloqueante só para o C4, e sem modo afetados um run reaproveitado é sempre de suíte inteira. O C1.7 falha fechado, com custo de partes no push e sem risco.
- **C1.8:** `provar` não foi tocado, e a promoção não muda.
- **Guarda `if selo:`:** o corpo virou incondicional. O ramo sem selo é provado pelo mutante que desliga a condição do selo em `scripts/arvore-testada.py:230` (morreu, rodado aqui). Os mutantes da contagem `len(selos) == 1` e da igualdade exata do nome também cobrem esse ramo. As specs antigas (`v048-mutante-selo-arvore.json` e `v0481-f6-arvore-envio.json`) foram reapontadas para as linhas novas e estão verdes no CI.

Práticas: as mensagens seguem Conventional Commits em português. Há um fragmento em `changelog.d/`, e o `forge-check docs` e a suíte ficam com o CI. Os achados A1 a A4 são só texto desatualizado e não bloqueiam.

Mutantes rodados aqui (spec `tests/mutantes/v049-c1-selo-suite-inteira.json`, 1 processo): o do selo exigido sempre (`scripts/arvore-testada.py:230`), o da base fora do head com árvore igual (`:222`) e o do reuso do parâmetro de ancestralidade (`:175`). Os três morreram. O CI do head rodou as três specs do diff, todas verdes.

- ci: 5d75e5b711c33c16f00a104b88debc7303d241de verde
O `gh pr checks 1583` dá todos os checks verdes ou pulados, `instalação (python 3.14)` incluída. As exceções são `bateria (espera parecer)`, pendente, e `catraca` e `catraca (conferência)`, vermelhos por R-CONFORMIDADE e R-QA, que pedem o rótulo do dono depois do último envio.
- suíte: rc=0 módulos=tests.test_arvore_testada tests.test_ci_workflow.SeloDaSuiteInteira tests.test_suite_partes.FiacaoDoCI (62 testes)
