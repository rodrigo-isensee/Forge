---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-script-recusa
commit: 89a9c6e99a129e98d9add664c5d5c898ec8ffbd4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, E900.509 (PR 1827)

Aprovado, sem achados. É a parte do script do PR 1807, com dois acréscimos: a leitura do alternate com acento ou aspas e os textos.

- ci: 89a9c6e99a129e98d9add664c5d5c898ec8ffbd4 verde

## O que mudou em relação ao PR 1807
Comparei `scripts/promover-homolog.py`, o teste dele e a spec `z075-promover-conferir-ref.json` com a branch `melhoria/v052-promocao-sai-do-rascunho`. A spec é igual; no script e no teste, só isto muda:

| Mudança | Conferência |
|---|---|
| `sem_aspas` desfaz o escape que o git põe no caminho do alternate, e a leitura fixa `core.quotePath=true` | Correta. Sonda com o git 2.53.0 real em 14 nomes de pasta (acento, aspas, barra invertida, tab, CR, controle, byte que não é UTF-8, `: ` no meio): o caminho lido é o do disco em todos, e nenhum recusa. |
| O teste do grafo adulterado no alternate passa a usar o caminho com acento e aspas | A recusa continua a valer nesse caminho. Sozinho não distingue as duas causas, porque um caminho mal lido também recusa; o teste novo, do alternate íntegro, cobre esse lado. |
| Docstrings e changelog prometem só as quatro formas | Conferem com o código e fecham o recomendado de texto da segurança no PR 1807. |

## Valor esperado trocado em `ContraMain`
A catraca pede para conferir `test_release_valendo_contra_a_main_passa_e_diz_o_comando`. A troca é legítima e não afrouxa: o script agora resolve a `origin/develop` uma vez, pelo nome inteiro, e passa o sha ao `forge-check pr`. O teste espera esse sha exato, lido de `refs/remotes/origin/develop`, no lugar do nome curto, que uma tag ou branch homônima poderia tomar. O código de saída 0 e a frase "valem contra a main" seguem conferidos.

## Tamanho e afrouxamento
- 90 linhas mexidas no script (74 a mais, 16 a menos), dentro do teto do H1. A divisão pedida no review do PR 1807 está feita: nada em `hooks/`.
- Nenhum controle afrouxa: as mudanças de comportamento são recusas novas, além da opção `--homolog`.

## Provas
- `RefsPeloNomeInteiro` e `ContraMain`, de `tests.test_promover_homolog`: 17 testes, `OK`, na cópia de revisão.
- A guarda nova, chamada nesta cópia de revisão, que tem alternate real, não recusou.
- CI do commit revisado, por `gh pr checks 1827`: suíte nas dez partes, instalação, `catraca` e mutação das três specs do diff em `pass`. Falta só `bateria (espera parecer)`. Os mutantes não foram rodados à mão.
- Não conferi a promoção de ponta a ponta com o `gh` real.
