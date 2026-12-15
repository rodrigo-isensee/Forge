---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-prazo
commit: e9b5a1ad156611a3652d46df813a518d06ee8757
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-14
---
# Review de devops: v049 (PR 1498, prazo por spec no job mutantes do diário)

- ci: e9b5a1ad156611a3652d46df813a518d06ee8757 verde via 72588fe8d9b809de96133e3af9ffd382b0cd4d6b

## Achados
- A1 (recomendado) .github/workflows/diario.yml:148 · `timeout 900` sem `-k`: spec que segure o SIGTERM prende o job até os 60 min (cancelled, sem nomear a spec). Trocar por `timeout -k 30 900` e tratar rc 137 como prazo junto do 124 (linha 149); só o `-k` faria o 137 cair em "vivo ou inválido".

## Detalhes
Aprovado. O diff em `.github/` é um só passo do job `mutantes`: `timeout 900` por spec, rc 124 nomeia a spec e o laço segue, o tempo de cada spec vai ao resumo, e a falta do `timeout` no runner falha fechado. Permissões, SHAs de ações, `timeout-minutes: 60` do job e entradas não confiáveis ficam como estavam; nada novo interpolado em `run:`. O custo no CI não sobe: o prazo só encurta o pior caso.

A1, a avaliação pedida: não bloqueia o objetivo do PR. O objetivo é que a spec lenta saia nomeada em vez de o job inteiro cancelar, e isso vale para o caso real, uma spec que só demora: o `forge-mutante` instala tratador de SIGTERM (bin/forge-mutante:305 e 1647), apaga as cópias e sai; os filhos de teste ficam em sessão própria e o `finally` os mata com SIGKILL (:316-340). O `timeout` devolve 124 mesmo quando o filho sai com 143. O que o `-k` cobre é o tratador ou a limpeza travados, caso hipotético sem ocorrência registrada. Vale adotar porque custa uma flag, desde que se ajuste o rc: com `-k` o `timeout` devolve 137 se precisar do SIGKILL. Nota: um SIGKILL no pai deixa órfãos os filhos em sessão própria, que morrem pelo prazo interno do `forge-mutante`; é aceitável.

Ferramentas: `shellcheck` presente. `actionlint` ausente na estação (achado de ambiente; quem instala é `scripts/preparar-estacao.sh`), e o `zizmor` também; a conferência do workflow ficou na leitura do diff e no CI do head, verde. Teste novo `tests/test_diario_mutantes_prazo.py` e mutantes declarados passaram no CI.

## Custo e rollback
Sem minuto novo de CI, sem serviço pago (`R-CUSTO`). Volta: reverter o commit `e9b5a1ad`, que restaura o laço anterior sem prazo por spec.
