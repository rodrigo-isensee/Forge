---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-qa-janela-carga
commit: aa3e5ef954aa607ad0a229551919774853d43139
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049-qa-janela-carga (PR 1324, volta 1, E1.996)

Delta lido (`forge-check parecer delta`, `7abcb5fb..aa3e5ef9`): no domínio, só `skills/qa-testing/SKILL.md:45-48`; fora dele, `tests/test_qa_janela_carga.py` (lido para conferir que nada afrouxa) e o fragmento do changelog. A rodada anterior fica no git (`afd8d37d`).

## Gatilhos
Gatilhos: arquivo de controle (`bin/forge-testes`, MAPA; sem mudança no delta)

## Detalhe do delta
- **A1 do review (host sem PSI):** o item agora lê `cpu.pressure` ou, sem ele, `cpu.stat` (usage, throttled). Neste host (kernel 6.12 uek, cgroup2) `/proc/pressure/cpu` não existe e o `cpu.stat` do cgroup traz `usage_usec`, `nr_throttled` e `throttled_usec`: o texto vale sem PSI. Resolvido.
- **Nada afrouxa:** `/proc/loadavg` segue proibido e a falta da janela segue inconclusiva (falha fechada). O teste exige as duas fontes (`tests/test_qa_janela_carga.py:48-51`) e ganhou `test_sem_cpu_stat_reprova`; nenhuma checagem saiu. Nenhuma ferramenta do Forge é prometida.
- **Tetos:** item em 4 linhas (91, 97, 95, 43 colunas); a skill tem 11086 caracteres (teto 11761).
- **Teste:** `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_qa_janela_carga`: 13 testes, OK. Suíte inteira no CI do head (`gh pr checks 1324`: tudo verde ou pulado por evento; `bateria (espera parecer)` aguarda este parecer).
- **Ordem de merge:** a main está em 0.49.2 e o PR em rascunho; entra só depois da 0.49.3 na main (condição do merge, não do parecer).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Delta só de texto e teste, sem dependência nem segredo: varreduras de segredo e de dependências não se aplicam.
