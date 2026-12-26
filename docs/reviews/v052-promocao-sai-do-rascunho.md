---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-sai-do-rascunho
commit: 236018f7746e8be7140027854922fc24bd15afa4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, E900.496 (PR 1807, volta E900.474)

Aprovado, com um recomendado. O bloqueante anterior está fechado nos dois modos do script e no hook, com teste e mutante. O código está pronto; o tamanho, não: pela regra, o PR deve ser dividido.

- ci: 236018f7746e8be7140027854922fc24bd15afa4 verde

## Achados
- A1 (recomendado) scripts/promover-homolog.py:231 · o item passa do teto e a exceção do H1 não se aplica: o corpo diz que o script poderia entrar antes, e ele passa sozinho nos testes do seu módulo sobre a base. Correção: dividir em dois PRs, script e depois hook, ou o dono aceitar o PR inteiro.

## Achados anteriores
Delta lido: `ad6989405..236018f77`, por `forge-check parecer delta`, inteiro.

| Achado de `49d066d55` | Estado | Prova |
|---|---|---|
| A1, sondas S2 (`--conferir-ref`) e S3 (`--dry-run`) | fechado | `RefsPeloNomeInteiro.test_estado_local_nao_salva_o_parecer_desatualizado`: os dois modos recusam com pai enxertado, história rasa e commit-graph que não confere, da cópia e do alternate. |
| A1, sonda S1 (`gh pr ready` pelo hook) | fechado | O teste de mesmo nome em `Recusadas`: recusa nas mesmas quatro formas. |
| A2, motivo do `teto: excedido` | parcial | O corpo trocou o motivo falso pelo verdadeiro, mas o verdadeiro não é o que a exceção aceita. Segue no A1 acima. |
| A3, espaço depois da vírgula | fechado | `hooks/parecer.py:44`. |

## Tamanho: exceção ou divisão
São 221 linhas de código, sem contar as 2 do `hooks/hooks.json`. A exceção do H1 vale só quando o corte deixa a suíte vermelha, e não é o caso:

- **Primeiro PR, o script:** 84 linhas. Com os testes dele, sobre a base `385cc24ba`, o módulo `tests.test_promover_homolog` passou nos 89 testes. A suíte inteira dessa parte não foi rodada.
- **Segundo PR, o hook:** 137 linhas, mais as 2 do `hooks.json`, sobre o primeiro.

A minha recomendação é dividir. Há tempo, porque o PR está fora da 0.50.9. O custo é uma rodada nova de pareceres em cada parte. Manter inteiro é exceção a uma decisão do dono, e só ele a dá. Não reprova: o ponto já era recomendado na rodada anterior, a catraca aceita a linha declarada e o comportamento foi revisado inteiro.

## O que o delta traz além do conserto
- O script deixa de herdar as variáveis `GIT_*` nas leituras, como o `forge-check`; só o `fetch` as mantém. As duas pontas têm teste e mutante.
- Commit-graph íntegro não recusa (`test_commit_graph_integro_nao_recusa`), e a guarda vale também em worktree.
- A guarda nova só roda na release. Nenhum workflow de `.github/` chama o script, então a recusa da história rasa não alcança os checkouts rasos do CI.
- A promessa do changelog sobre "os objetos lidos" é maior que a guarda: é o A1 da segurança (E900.495), recomendado, que não repito aqui.

## Há afrouxamento real?
**afrouxamento real: sim, só o mandado.** O hook passa a aceitar do agente o `gh pr ready promocao/<versão>` com a conferência aprovada, pela ordem do dono de 25/12, 22:14. O título declara. O delta desta volta só acrescenta recusa.

## Pendência no corpo do PR
O corpo diz que o rótulo `afrouxa-regra` não foi pedido nem aplicado. Ele está no PR desde 26/12, 14:53 UTC, e o PR saiu do rascunho no mesmo minuto. Falta corrigir o texto, com a referência da autorização do rótulo.

## Provas
- `tests.test_promover_homolog.RefsPeloNomeInteiro` e `tests.test_hook_promocao_sai_do_rascunho`: 43 testes, `OK`, na cópia de revisão.
- CI do commit revisado, lido pelos check-runs: suíte, `bateria (python 3.14)`, instalação e mutação das sete specs do diff em sucesso. A `catraca` falhou uma vez e passou na execução seguinte.
- O `gh` real não foi exercitado nesse comando.
