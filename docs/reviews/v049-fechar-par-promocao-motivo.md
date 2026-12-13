---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-par-promocao-motivo
commit: 9285a659d373754a433d0417b9d6351e82445b66
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1680, PR 1418, revalidação no head 9285a659)

Revalidação. O parecer anterior aprovou o head 60a07ac8 (E1.1653). Li o delta pelo `forge-check parecer delta docs/reviews/v049-fechar-par-promocao-motivo.md`, que deu `revalida: sim (desatualizado: bin/forge-fechar mudou depois do parecer ...)`. O delta 60a07ac8..9285a659 (commits a538862f e dc71d4d6, só pareceres, e 9285a659, E1.1677) toca código, então este parecer cobre só o 9285a659: 3 linhas em `bin/forge-fechar`, os mutantes M4 a M6 na spec e 2 testes em `FecharPromoverP1Motivo`.

- ci: 9285a659d373754a433d0417b9d6351e82445b66 verde

## O que foi conferido
- Código: depois da captura, `par_de_promocao` troca todo caractere de controle do `motivo_par` por espaço e, acima de 300, guarda os últimos 300 com `...` na frente. Isso resolve o A1 recomendado da rodada anterior (era o stderr da catraca com várias linhas e sem teto). O rc sai sem mudança (`return "$rc"` depois da limpeza), e o `die` do P1 continua com o mesmo código e no mesmo ponto. Com `set -u` não quebra: o `motivo_par` já recebeu valor na captura. O item soma 20 linhas a mais e 5 a menos em `bin/forge-fechar` desde a base c47babc8, abaixo das 150 do H1.
- Testes: `python3 -m unittest tests.test_fechar_promover_dryrun` deu 13 testes OK. Rodei o script de 60a07ac8 com os testes do head: `test_stderr_da_catraca_vira_uma_linha_com_os_ultimos_300` falha (1 falha em 5), ou seja, vermelho antes do delta. `test_catraca_de_blob_diferente_da_develop_diz_recusado_e_nao_culpa_a_versao` já passava em 60a07ac8, como esperado: ele protege o `except BaseException` que já existia (A1 do QA, guarda do M4).
- Mutantes: `bin/forge-mutante` recusou por carga (load1/nproc 1.00 no teto 0.75). Matei à mão M4, M5 e M6, cada um aplicado sozinho com os testes que a spec declara: os três morrem (rc 1). Os `de` de M1 a M6 aparecem uma vez cada no head, então a spec não ficou desatualizada (AR-12). `forge-mutante --cobertura --base 60a07ac8` deu as duas guardas novas cobertas (1818 M6, 1819 M5).
- `shellcheck bin/forge-fechar`: sem aviso. `forge-check classe`: C (sensível da catraca e teste de controle), com review, QA e segurança no mesmo head.

## Parecer
Aprovado. O delta só limpa e corta o motivo, sem mudar o rc nem a recusa, e os mutantes declarados morrem. O A1 recomendado da rodada anterior está resolvido.
