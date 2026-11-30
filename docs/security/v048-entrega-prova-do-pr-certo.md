---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-prova-do-pr-certo
commit: 5c1bbefe471e288e22209167c90f116ace5bd35b
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.772, PR 1063, E14.728)

Gatilhos: controle do Forge (`forge-check entrega` confere a prova de mutação e de pronto do autor, `R-PROVA`).

Escopo lido: `c7616aea..5c1bbefe`, `bin/forge-check` (3755-3847, 11965-11966), `tests/test_meta85_entrega.py`, as duas specs de mutante, o fragmento do changelog.

O que o controle passa a barrar (provado por sonda própria no head): o log do PR 1051 (linha `forge-mutante` de outro pedido e de outro rev com `head=` colado) reprova por rev; o log de pronto do envio leve (`sem testes locais`) reprova; pronto sem `Ran <n> tests`/`<n> passed` reprova. Os 22 testes de `tests.test_meta85_entrega` passam; os 8 mutantes da spec nova (EP-M1..EP-M8) morreram no head; o M4 de `tests/mutantes/v0479-meta85-forge-check.json` só acompanha a nova assinatura de `motivo_da_prova` (o trecho `de` tem de existir no arquivo) e continua morrendo (`bin/forge-check:3798`): justificado. A mudança só aperta a regra; nada afrouxa.

## Achados
- A1 (bloqueante) bin/forge-check:3755 · Na volta (`--desde`) as specs vêm só do delta: spec commitada antes da conferida some, o log legítimo com a linha do próprio pedido reprova (de outro pedido) e o log com a linha apagada passa só com head=; o controle empurra o autor a editar o log. Ler as specs de base-sha..head.
- A2 (recomendado) bin/forge-check:3836 · Basta uma linha de qualquer spec do diff com o `pedido` (id do pedido, não da spec): passa a rodada parcial (`--ids`, só a spec alheia tocada) e a de outra spec do mesmo pedido no head. Conferir os `spec=<sha256>` da linha contra os blobs das specs da branch e recusar `só os ids:`.

## Sondas
- S1 · volta: spec p-certo e código no commit conferido c1, depois só código; `entrega --desde c1 --mutantes` com `forge-mutante: pedido=p-certo rev=<head12>` · espera: rc=0 · obtido: rc=1, a linha do forge-mutante é de outro pedido (fora das specs do diff)
- S2 · mesma volta de S1, `--mutantes` com só `head=<head>` e `rc=0` (linha do forge-mutante apagada) · espera: rc=1 (prova sem a linha da spec da branch) · obtido: rc=0, sem pendente

## Detalhe dos achados
**A1.** Evidência: `bin/forge-check:3755` passa `arquivos` (o escopo já recortado pelo `--desde`) a `pedidos_das_specs`; `motivo_da_mutacao` (3827-3838) trata conjunto vazio como "sem spec, vale só o head=". Caminho: na volta, o caso comum depois da 1.ª rodada, o autor que roda a mutação de verdade é barrado, e a saída que a ferramenta aceita é apagar a linha `forge-mutante` do log, que é a própria forja do PR 1051 em outra forma; a forja sem linha passa em toda volta cuja spec não mudou. Severidade: média (o controle é contornado no ciclo em que mais é usado, e o defeito ensina a editar a prova). Correção mínima: em `pedidos_das_specs`, ler as specs de `tests/mutantes/` do intervalo base-sha..head (a branch inteira), não do delta; teste novo com `--desde` nos dois sentidos (S1 passa, S2 reprova). Esforço: P. Dono: tech-lead (autor do E14.728).

**A2.** Evidência: `bin/forge-check:3830-3837` exige ao menos uma linha e só confere `pedido` e `rev`; o campo `pedido` da spec é o id do pedido (`v048`, `v0478`), comum a dezenas de PRs. Reproduzido no head: `forge-mutante tests/mutantes/v0479-meta85-forge-check.json --ids M4` imprime `só os ids: M4` e `forge-mutante: pedido=v0478 rev=5c1bbefe471e ...`, e com a spec alheia no diff a sonda com uma só spec rodada (duas specs no diff) deu rc=0. Caminho: o autor entrega a rodada de um mutante só, ou só da spec alheia tocada (o caso deste próprio PR), sem rodar a spec do pedido. Severidade: baixa (exige rodar no head; não é log de outro head). Correção mínima: conferir que cada spec de `tests/mutantes/` da branch tem o seu `spec=<sha256 do blob no head>` em alguma linha do log, e recusar log com `só os ids:`. Esforço: P. Dono: tech-lead.

Risco residual (sem achado, proporcionalidade): todo conteúdo do log é escrito pelo autor; a forja deliberada que reescreva `pedido=`, `rev=` e `Ran <n> tests` continua passando, e o `rc=0` da última linha não prova o rc real. A defesa contra ela segue sendo o revisor rodar a mutação no head (como no E14.724).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, sondas próprias com o arnês de `tests/test_meta85_entrega.py` (cópia temporária), `forge-mutante` no head. CI do head ainda com a suíte pendente na hora do parecer.
