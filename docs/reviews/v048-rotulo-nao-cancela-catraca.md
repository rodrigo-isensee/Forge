---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-nao-cancela-catraca
commit: 8a7b1fef76a3ff569dcbe0b00e5bc8dfd3773a18
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (melhoria/v048-rotulo-nao-cancela-catraca, #1133, E14.1334)

1ª rodada, só o diff `81ac7f1a..8a7b1fef` (4 arquivos, +120 −2; código: 5 linhas em `.github/workflows/catraca.yml`).

## Achados
- A1 (bloqueante) .github/workflows/catraca.yml:17 · Rodadas de rótulo em grupos próprios correm em paralelo: o dono põe o rótulo (L1 lê `labeled`, verde) e o tira antes de L1 acabar (L2 lê `unlabeled`, vai à espera ou vermelho); o `catraca` de L1 termina depois e vale verde com o rótulo revogado.
- A2 (bloqueante) .github/workflows/catraca.yml:18 · `unlabeled` deixou de cancelar a rodada do código: push com rótulo válido pelo conteúdo (P9) lê o rótulo presente e fica verde depois da revogação. A revogação tem de vencer; sugestão: `unlabeled` volta a cancelar (grupo do código) e rótulos num grupo único que cancela.
- A3 (recomendado) tests/test_catraca_rotulo_nao_cancela.py:56 · O teste e o M2 fixam a brecha do A1 (dois rótulos nunca dividem grupo); com a correção, o teste deve afirmar que o evento mais novo do rótulo decide.
- A4 (recomendado) .github/workflows/catraca.yml:15 · O comentário diz que a espera lê o último catraca do head; com rodadas paralelas, `sort_by(.started_at)` (linha 62) não ordena as decisões, e o agregador de L1 pode ainda não existir quando L2 lê.
- A5 (recomendado) .github/workflows/catraca.yml:13 · Evidência do defeito: o run 46840249483 citado no PR hoje está `success` (conferência e espera), sem `cancelled`; cite o run ou a tentativa que mostra o cancelado preso.

## Sondas

## Parecer
Reprovado. A pergunta do brief era se a mudança abre brecha para a checagem obrigatória ficar verde com rodada velha: abre. Antes, todo evento do PR caía no mesmo grupo e cancelava o anterior, então a decisão vinha sempre da rodada do evento mais novo. Agora a de rótulo ganhou um grupo por `run_id` que não cancela, e o `unlabeled` também não cancela mais a rodada do código. Com isso, a rodada que decide é a que termina por último, não a do evento mais novo.

Sequência do A1, lida no código, sem sonda (workflow do GitHub, sem execução local):
1. Head H pede o rótulo. O dono põe `afrouxa-regra` e dispara L1. A conferência de L1 lê os eventos (`tests/catraca.py:1665`, `rotulo_liberado`): `labeled` pelo dono depois do push dá rc 0, success.
2. Durante os cerca de 30 s da conferência de L1, o dono tira o rótulo e dispara L2, em outro grupo, sem cancelar L1. L2 lê `unlabeled` e sai com rc 3. A espera (linha 62) lê o último `catraca` de H: o de L1 ainda não existe ou está em andamento, e L2 termina como `catraca (espera rótulo)` ou como `catraca` vermelho.
3. O agregador de L1 cria depois o `catraca` verde em H, que fica sendo o check mais recente com esse nome.

O A2 é a mesma brecha entre a rodada do código e a revogação. O gatilho é real: o dono revogar logo depois de pôr o rótulo. O resultado é a falha aberta da R-CONFORMIDADE (ADR 0008) que o comentário da linha 15 afirma não existir.

Direção da correção, a critério do autor: a revogação (`unlabeled`) cancela como antes, porque a rodada dela publica o próprio veredito e o `always()` do agregador reprova a cancelada, o que barra corretamente. As rodadas de `labeled` ficam num grupo único que cancela (o rótulo mais novo decide), separado do código. Ainda falta provar que isso resolve o caso de #1129 (A5).

## Verificações
- Testes do diff, à mão no head 8a7b1fef: `python3 -m unittest tests.test_catraca_rotulo_nao_cancela` · Ran 6 tests, OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-rotulo-nao-cancela-catraca.json` · M1 a M5 morreram.
- ci: 8a7b1fef76a3ff569dcbe0b00e5bc8dfd3773a18 verde
- `gh pr checks 1133`: suíte 1/10 a 10/10, bateria (passos, verificações longas, python 3.14, pareceres, espera parecer), instalação, teto de pulados, árvore já provada e catraca (conferência) em pass. `catraca (espera rótulo)` em pass, ou seja, o check exigido `catraca` está pendente à espera do rótulo do dono.
- Tamanho: 5 linhas de código, dentro do H1.
