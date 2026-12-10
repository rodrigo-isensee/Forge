---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-volta-logs-por-agente
commit: 117e075ab0d2d0599e78c3145e932e362840ce35
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (BRIEF-VOLTA-LOGS-DE-NOME-COMUM, PR 1345)

Etapa E1.1092, brief v049-tech-lead-610, head 117e075a, base 272ca1f1. Primeira rodada.

- ci: 117e075ab0d2d0599e78c3145e932e362840ce35 verde

## Parecer
Aprovado. Faz o que a E1.1090 pede, nem mais nem menos; os itens do Entregar batem com os commits: a volta passa a usar `provas_do_pq(pedido, branch, papel)` e o `PROVAS_DO_PQ` sai do código (95e37a95), o Entregar da volta ganha a linha que cria os logs do PQ do autor (1eea1298) e a subpasta comum de /tmp leva o log a /tmp (117e075a).

**Afrouxa regra? Não.** O rótulo pedido pelo `forge-abrir-pr` vem só de o diff tocar `bin/forge-check`. As checagens EJ 88, EJ 96 e EJ 101 (`travas_dos_evals`, bin/forge-check:10553-10594) e o `TMP_PROPRIO` ficam intocados; `tests/config.json` (invariantes), `docs/regras/` e `hooks/` não estão no diff. O que muda é o gerador do brief, que passa a escrever um caminho que essas checagens aceitam: o predicado novo de bin/forge-check:10983 (`pedido not in partes[2]` e sem o prefixo `TMP_PROPRIO`) é o mesmo do EJ 88 (bin/forge-check:10581), sem o caso `XXXXXX`, que o gerador nunca produz. Os testes de conferência do brief preenchido (`test_entregar_cria_os_logs_e_a_conferencia_aceita`, `test_subpasta_comum_de_tmp_cai_no_tmp_e_a_conferencia_aceita`) exigem rc=0 nas checagens como estão, sem exceção nova.

**O log em /tmp reabre a sobrescrita entre agentes? Não.** A unicidade entre agentes vem do nome do arquivo, `forge-{mutantes,pronto}-<pedido>-<branch>-<papel>.log`, e ele não muda quando a pasta cai para /tmp. Sondado nesta cópia com `provas_do_pq("v049", "melhoria/a", "qa"|"dev")`: `/tmp/comum/p1` e `/tmp/tmp.AbC123` dão `/tmp/forge-mutantes-v049-melhoria-a-qa.log` e `...-dev.log`, distintos por papel; `/tmp/claude-0/s/1`, `/tmp/v049-x` e `/var/x` mantêm a pasta. A colisão que resta é entre duas sessões com o mesmo pedido, a mesma branch e o mesmo papel, que já existia dentro de uma sessão (os agentes dela dividem o TMPDIR) e que o H2 (um autor por branch até o merge) não admite. Arquivo solto em /tmp com o id do pedido é o que o EJ 101 aceita.

Código: `seguro` sobe para antes do Entregar e guarda tanto a linha nova quanto o PQ, sem chance de um sair sem o outro; o `provas.split()` em 4 partes vale porque o caminho passou pelo `valor_de_shell_seguro` (com espaço cai em /tmp). A troca em `LogsPorAgente` para `FORA_DO_TMP` é necessária (o `self.tmp` está em /tmp sem o pedido) e mantém o que o teste afirma. A `VoltaPorAgente` anula os testes herdados de `BriefDeVolta`, que seguem rodando no módulo deles. Tamanho: 12 linhas de código em `bin/forge-check`, dentro do H1. Três commits em Conventional Commits em português; fragmento em `changelog.d/` no formato.

Guardas do diff: bin/forge-check:5686 (`if seguro:`) e 10983 (o `if` da subpasta comum), com M3 e M4 em `tests/mutantes/v049-volta-logs-por-agente.json`, cada uma com teste de comportamento do ramo; M1 e M2 cobrem o papel e a branch no nome.

Provas rodadas nesta cópia (`/root/.forge-contrib/wt/v049-volta-logs-por-agente-tech-lead-2`, FORGE_SUITE_PROCS=1, um módulo por vez):
- `python3 -m unittest tests.test_rascunho_por_agente`: 10 OK em 14,8 s.
- `python3 -m unittest tests.test_volta_por_delta.BriefDeVolta`: 35 OK em 63,9 s.
- `bin/forge-mutante tests/mutantes/v049-volta-logs-por-agente.json`: M1 a M4 mortos (bin/forge-check:5685, 5685, 5686, 10983).
- `bin/forge-mutante --cobertura --base 272ca1f1`: as linhas 5686 e 10983 cobertas por M3 e M4; nenhuma condição do diff sem mutante.
- CI do head: `gh pr checks 1345` todo verde fora `catraca` (espera o rótulo do dono) e `bateria (espera parecer)`, pendente por este parecer.
