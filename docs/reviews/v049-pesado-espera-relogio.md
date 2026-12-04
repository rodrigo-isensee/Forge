---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pesado-espera-relogio
commit: 313f9b1e31a2c814fe9ea82f89f4a6835707382f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v049, PR 1162 (espera do pesado pelo relógio), revalidação E1.67

## Achados
- A1 (recomendado) hooks/pesado.py:342 · `bash -c - "bin/forge-mutante x.json"` sai leve: o `-` sozinho encerra as opções como o `--`, e `texto_do_c` o devolve como o texto (S1). Já escapava antes do diff; segue como ideia com o A7 da segurança (ordem do dono 03/12).
- A2 (recomendado) tests/test_hooks.py:4386 · `test_partida_lenta_recusa_o_merge_antes_do_corte` oscila: no run 47243268813 deste head falhou (recusou, mas citou 3 s em vez de 7,5 s) e passou no rerun. Fora do diff; vira cartão de teste de tempo instável.
- A3 (recomendado) tests/mutantes/v049-pesado-espera-relogio-2.json:1 · a spec soma 14 mutantes (M9 a M22); passou de 8, os novos iriam num `-3.json`. A catraca passou; não bloqueia.

## Sondas
- S1 · `pesado.pesado('bash -c - "bin/forge-mutante x.json"', pesado.PESADOS_DO_FORGE)` no head e22da1dc · espera: True · obtido: False

## Parecer
Delta lido (`forge-check parecer delta`, intervalo e22da1dc..313f9b1e, no domínio: só `tests/mutantes/v049-pesado-espera-relogio-2.json`, +41 linhas, os mutantes M19 a M22). Nenhuma linha de código mudou.

Os quatro mutantes fecham as guardas da `texto_do_c` que faltavam (o A10): M19 no laço (linha 338, `j + 1 < len`), M20 no `--` isolado (340), M21 no `return j if c` (343) e M22 na leitura das longas (345). Cada `de` aparece uma vez só em `hooks/pesado.py`, e cada teste citado exercita o ramo de falha pelo comportamento (`FormasComOpcaoComArgumento`), sem ler o texto da fonte. Rodei `bin/forge-mutante tests/mutantes/v049-pesado-espera-relogio-2.json --ids M19,M20,M21,M22 --processos 1` com a carga em 3,44: os 4 morreram, rc=0. `bin/forge-mutante --cobertura --base 80c46489` dá rc=0: toda guarda mudada do diff tem mutante declarado.

CI do head: a `suíte (python 3.12, parte 2/10)` falhou na primeira execução, num teste de tempo do hook `parecer` que a branch não toca (A2). O diff em `tests/test_hooks.py` só muda comentários, e `hooks/parecer.py` e `hooks/_comum.py` não mudam. Depois do rerun do job, ficou verde no mesmo head. Todos os checks estão verdes, fora `bateria (espera parecer)`, que espera este parecer.

Fora do domínio deste parecer: A7 a A9 da segurança seguem como ideias (ordem do dono 03/12).

- ci: 313f9b1e31a2c814fe9ea82f89f4a6835707382f verde
