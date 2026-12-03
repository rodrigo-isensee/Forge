---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-promocao-p6-cancelado
commit: 8f148ddcba9bc8449a5a0f32ce3adbf2e353560a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v049 · PR 1163, o P6 do forge-fechar --promover com o cancelado superado (E1.21)

Sou uma instância diferente da autora (E1.13). Esta é a 1.ª rodada, no head 8f148ddc, com base develop 80c46489. O QA (E1.22) e a segurança (E1.23) revisam o mesmo head em paralelo.

## Escopo lido
- Diff `80c46489...8f148ddc`: `bin/forge-fechar` (+13/-1: `p3_cancelado=0` no topo, o filtro awk em `checks_do_head_verdes` e o `p3_cancelado=1` no ramo `cancelado` do P3), a classe `PromocaoP6Cancelado` em `tests/test_promover_homolog.py` (6 testes), a spec `tests/mutantes/v049-promocao-p6-cancelado.json` (M1 a M8), o `de` do IL-M61 alinhado e o fragmento `changelog.d/`.
- Tamanho (H1): 13 linhas de código, com um comportamento só (a execução superada sai da conta antes do julgamento).

## Checklist
1. **Faz o pedido.** Trata o caso real da 0.48.4: o push da marca foi cancelado e o PR trouxe os mesmos nomes em skipped. A execução superada por outra mais nova do mesmo nome, em success ou skipped, sai da conta quando terminou cancelled ou quando o P3 achou o push cancelado. Continuam parando: uma falha sem execução mais nova, uma falha mais nova que o skipped, uma falha superada com o push verde e uma parte expandida da matriz sem par no PR. O exigido que só tem execuções cancelled e skipped fica ausente e para, porque o skipped nunca vale como verde: o laço dos exigidos segue com `$4 != "skipped"`.
2. **Regras.** A conta dos exigidos e o FECHAR-NUNCA-AUTO não mudam. A mudança só tira da entrada a linha superada. O `p3_cancelado` nasce 0 depois do `set -euo pipefail` e não vem do ambiente (M1 e `test_o_ambiente_nao_liga_o_p3_cancelado`). Nenhum trecho de `invariantes` foi tocado, e a catraca (conferência) passou.
3. **Legibilidade.** O awk é curto. O comentário cita o ID e o run real. A função é compartilhada, e o comentário novo fala só do P6 (A1).
4. **Erros e entradas.** O filtro mantém `NF >= 4`. Uma linha fora da forma cai, como já caía nos awk seguintes. O id é comparado como número (`$2 + 0`).
5. **Segurança.** O parecer é do `security-engineer` (E1.23), no mesmo head.
7. **Testes.** São testes de comportamento em subprocesso, no ambiente do `test_fechar_lote`, cobrindo os ramos de passar e de parar. Há um mutante por linha de guarda, e todos morreram (abaixo).
9. **Commits.** Um commit só, em Conventional Commits em português.
10–13. Não há ADR, mecanismo novo nem flag. O teste de ausência não muda.

## Verificação
- ci: 8f148ddcba9bc8449a5a0f32ce3adbf2e353560a verde
- Pelo `gh pr checks 1163`, todos os checks do head passaram (suíte 10/10, instalação, passos, verificações longas, teto de pulados, catraca (conferência), árvore já provada). Os jobs "push na develop" ficaram em skipped, como devem no PR. Só `bateria (espera parecer)` aguarda os pareceres.
- `python3 -m unittest tests.test_promover_homolog.PromocaoP6Cancelado`: 6 testes, OK.
- Mutação: `bin/forge-mutante --processos 1 tests/mutantes/v049-promocao-p6-cancelado.json`, rodada com carga 7.74, rev 8f148ddcba9b. M1 a M8 morreram.

## Achados
- A1 (recomendado) bin/forge-fechar:1189 · o filtro vive em checks_do_head_verdes, que também serve o passo 6: ali o cancelled superado por skipped do mesmo nome passa a sair da conta, mas o comentário fala só do P6 e não há teste no passo 6; dizer isso no comentário e cobrir com um teste

## Parecer
Aprovado. O diff corrige o P6 no caso real da 0.48.4 sem tocar a conta dos exigidos: o skipped não vira verde e o exigido sem success fica ausente. O `p3_cancelado` não vem do ambiente. O CI do head está verde, e os 8 mutantes declarados morreram. O A1 é uma recomendação: o efeito no passo 6 é coerente com a regra de antes (a execução mais recente é a pulada), mas falta dizê-lo e testá-lo. Ele vira cartão depois do merge (`R-REVIEW`).
