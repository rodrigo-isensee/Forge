---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-par-promocao-motivo
commit: 60a07ac863308aeb0495e960f3fcd02e111ae284
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1653, PR 1418, P1 do --promover separa a catraca ilegível do par fora da tabela)

Primeira rodada (sem parecer anterior na branch; `forge-check parecer delta` não achou o arquivo). Base c47babc8, head 60a07ac8 (f61d2c68 do E1.1647 mais o realinhamento de IL-M69 e IL-M71 do E1.1665).

- ci: 60a07ac863308aeb0495e960f3fcd02e111ae284 verde

## O que foi conferido
- Escopo: o diff de código fica em `par_de_promocao` e no P1 de `promover_marca` (`bin/forge-fechar`, 17 linhas a mais e 5 a menos; abaixo das 150 do H1). Rc 0 segue par na tabela, rc 1 segue par fora dela com a mensagem antiga, outro rc é a catraca que não carregou, com o motivo em `motivo_par`. A recusa não muda: todo rc diferente de 0 para no P1 com `die` (código 1), no mesmo ponto de antes.
- O motivo vem só do stderr (`2>&1 >/dev/null`), e a linha da exceção sai cortada em 300 caracteres e sem quebra de linha. `except BaseException` pega também o `sys.exit(str)` do blob diferente: sonda local com blob esperado errado deu rc 2 e `SystemExit: forge-fechar: recusado: ... difere do da origin/develop conferida`.
- `r` é `local` em `promover_marca`; `motivo_par` é global de propósito (lido pelo chamador); com `set -euo pipefail`, `|| rc=$?` e `${motivo_par:-sem motivo}` são seguros.
- Teste: `FecharPromoverP1Motivo` vermelho na base (script da c47babc8 com o teste do head: 2 falhas, subtestes `sintaxe` e `ausente`) e verde no head (`python3 -m unittest tests.test_fechar_promover_dryrun`: 11 testes OK).
- Mutantes: `bin/forge-mutante` recusou por carga (load1/nproc 1.00 no teto 0.75); matei à mão M1, M2 e M3, cada um aplicado sozinho com o teste da spec: os três morrem (rc 1). `forge-mutante --cobertura --base c47babc8`: as 5 guardas mudadas estão cobertas (1815 M1, 1836 M2, 1837 M3, 1816 IL-M71, 1834 IL-M69).
- `shellcheck bin/forge-fechar`: sem aviso. `forge-check classe`: C (sensível da catraca e teste de controle), portões review, QA e segurança no mesmo head.
- Fragmento `changelog.d/v049-fechar-par-promocao-motivo.md` presente; `CHANGELOG.md` e versão intocados.

## Achados
- A1 (recomendado) bin/forge-fechar:1814 · só a linha da exceção é cortada e limpa; o que a catraca escrever no stderr antes de levantar entra no motivo_par com quebras e sem teto (sonda: catraca com print no stderr e raise deu motivo em 3 linhas); cortar e trocar \n no motivo_par inteiro

## Parecer
Aprovado. O item faz o que a E1.1647 pede, sem mudar o código nem o momento da recusa, com teste vermelho na base e mutantes mortos. A1 é recomendado: a catraca roda conferida pelo blob da develop e não escreve no stderr ao carregar, então hoje não há gatilho; a mensagem multilinha só afetaria o texto do `die`, não a recusa. Vai às ideias depois do merge.
