---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-promocao-p6-cancelado
commit: 8f148ddcba9bc8449a5a0f32ce3adbf2e353560a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (PR 1163, P6 do forge-fechar --promover com cancelado superado)

Escopo: diff `develop...8f148ddc` (bin/forge-fechar, changelog.d, tests/test_promover_homolog.py, specs de mutantes). Etapa E1.23. Controle da fábrica: o filtro decide se o merge da promoção acontece pela conta do dono (bypass do ruleset).

## Gatilhos
Gatilhos: controle da fábrica que decide merge (bin/forge-fechar, checks_do_head_verdes nos passos 6 e P6)

## Achados

## Sondas

## Detalhe dos achados
Sem achado bloqueante nem recomendado. O que foi conferido, com evidência:

1. **p3_cancelado não vem do ambiente.** `bin/forge-fechar:108` atribui `p3_cancelado=0` logo depois do `set -euo pipefail`, antes de qualquer função; o único lugar que o liga é o ramo `cancelado` do P3 (`bin/forge-fechar:1649`), no mesmo shell de `promover_marca`, que chama `checks_do_head_verdes P6` (`bin/forge-fechar:1700`) sem subshell. Se um dia o P3 rodar em subshell, a variável fica 0: falha fechada. Teste: `PromocaoP6Cancelado.test_o_ambiente_nao_liga_o_p3_cancelado` (passa `p3_cancelado=1` no ambiente com o push verde e espera a parada no P6); a spec `tests/mutantes/v049-promocao-p6-cancelado.json` traz o mutante que troca a linha 108 pela herança do ambiente.
2. **A execução superada não deixa passar falha real.** O filtro (`bin/forge-fechar:1189-1194`) só tira uma linha quando há execução do mesmo nome com id maior em success ou skipped e a linha não é success; sem o P3 cancelado, só sai `cancelled` (cancelado não é falha). `failure` só sai com `p3_cancelado=1`, o caso em que o run do push na marca foi cancelado (o agregador "checagem rápida (push na develop)" reprova por `always()` quando as pernas são canceladas, `.github/workflows/ci.yml:181-200`) e o PR de promoção roda a suíte inteira por não haver prova da develop. Falha mais nova que o skipped, falha sem execução mais nova e falha com o push verde seguem parando (`test_falha_de_verdade_para`, três subcasos). A falha que faz um job pular (needs vermelho) fica visível no job de origem, de outro nome, e não é filtrada.
3. **Check exigido ausente não passa.** O filtro roda antes da conta dos exigidos, que ignora skipped (`bin/forge-fechar:1198`): exigido só com cancelled superado e skipped fica `ausente` e espera ou para pelo prazo (`test_exigido_so_cancelado_e_pulado_fica_ausente_e_para`). Execução em success nunca sai da conta (condição `c[i] != "success"`).
4. **Superfície de ataque.** O nome do check-run não é preso ao app: um app instalado com escrita em checks poderia criar um skipped de mesmo nome e id maior e, com o P3 cancelado, esconder uma falha do push. Quem tem esse acesso já cria um success, que a regra anterior aceitava do mesmo jeito; não há ganho novo de privilégio. Ids de check-run são crescentes no servidor; id não numérico vira 0 e nunca supera.

Observação ao `tech-lead` (não é segurança): o filtro vive em `checks_do_head_verdes`, comum aos passos 6 e P6; o changelog fala só do P6. No passo 6 o efeito é só o `cancelled` superado por skipped do mesmo nome sair da conta, sem abrir falha.

Suíte: CI do head 8f148ddc todo verde (suíte em 10 partes, bateria, verificações longas com a instalação de ponta a ponta), exceto `bateria (espera parecer)`, pendente até os pareceres por desenho. Rodei só a classe nova `PromocaoP6Cancelado` (6 testes, OK) e a spec de mutantes do item (8 de 8 mutantes mortos, com a carga abaixo de 8).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do diff e leitura do workflow; ferramentas de varredura não se aplicam a este diff (sem dependência, segredo ou workflow alterado).
