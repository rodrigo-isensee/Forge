---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-pesado-espera-relogio
commit: 2fdbab2cf52e529c12aa4a2b3ac34fdb171465a2
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-03
---
# Review de devops: v049-pesado-espera-relogio (PR 1162, E1.12), prazo contra o timeout do hook

## Detalhes
- ci: 2fdbab2cf52e529c12aa4a2b3ac34fdb171465a2 verde

Escopo lido: diff `develop...2fdbab2c` de `hooks/pesado.py`, `bin/forge-testes`, o fragmento do changelog e o `timeout` do PreToolUse do pesado em `hooks/hooks.json` (300 s). Nada em `.github/`, `Dockerfile*`, `compose*` ou IaC mudou; sem custo novo (`R-CUSTO`) e sem escrita na `main` (`R-MAIN`).

- Prazo contra o timeout: `prazo_s()` = `min(espera_s(), 300 - 30)`; com `ESPERA_S` = 240 o prazo efetivo é 240 s, então a folga real até o runtime matar o hook é de 60 s (a margem de 30 s é só o teto de segurança). A variável de teste `FORGE_PESADO_ESPERA_S` só reduz (`min` com `ESPERA_S`), nunca alonga.
- Relógio: `time.monotonic()` no lugar da conta de voltas; o laço sempre faz ao menos uma volta e dorme `min(PASSO_S, restante)`, sem estourar o fim. O espelho `TIMEOUT_DO_HOOK_S` é amarrado ao `hooks.json` por teste (`test_o_espelho_do_timeout_e_o_do_hooks_json`), e `ESPERA_S <= TIMEOUT - MARGEM` também.
- Carga da máquina: a espera continua em `sleep` (sem CPU) com o mesmo passo de 0,5 s e as mesmas travas por volta; o diff não acrescenta processo nem leitura por volta. Mutante da spec do item não rodado: carga acima de 8 na consulta (12,2 de load) e a ordem do dono proíbe rodar com carga alta; o CI do head cobre a suíte.
- Recusa pelo hook: o mutante e a suíte dirigida recusam (exit 2) em vez de o runtime matar o hook e liberar; o restante segue com aviso, como a decisão 1b.
- `bin/forge-testes`: `test_hooks_pesado` entra no mapa `FORGE_CHECK`; consistente com o teste novo.

## Achados
- A1 (recomendado) hooks/pesado.py:518 · o flock de `hook.trava()` e `_maquina.trava()` não tem prazo; uma trava presa por outra sessão numa volta pode passar os 60 s de folga e o runtime mata o hook. Cartão depois do merge: flock não bloqueante com nova tentativa dentro do relógio.
