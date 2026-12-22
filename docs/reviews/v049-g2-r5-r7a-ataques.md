---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r5-r7a-ataques
commit: 327f47cf08ac337a1df308bc9a1009ce95f7b3bb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (E1.3260, PR 1644, E1.3162/E1.3220)

- ci: 327f47cf08ac337a1df308bc9a1009ce95f7b3bb verde

`gh pr checks 1644` no head 327f47cf: suíte 10/10, bateria (passos, python 3.14, verificações longas, suíte verde), instalação, mutação (lista e specs do diff), teto de pulados, árvore já provada e catraca (conferência) verdes; pendente só `bateria (espera parecer)`. Suíte não rerrodada (só docs no diff).

## Escopo conferido
1.ª rodada, diff inteiro de `477548e9..327f47cf`: 2 arquivos, 101 linhas, só documentação (`docs/security/ameacas/v049-g2-r5-r7a.md` novo e o fragmento `changelog.d/v049-g2-r5-r7a-ataques.md`). Nenhum código, teste ou workflow; sem guarda nova, sem mutante a declarar; teto H1 não se aplica.
- Entregar contra commits: E1.3162 (o documento) em 6d907ea8; E1.3220 (fragmento e PR) em 19acbb5a e no merge da `develop` 327f47cf. Nada pendente.
- Citações de código: o documento declara a base lida `1d6dff5bb`. Conferi nela `bin/forge-check:1718, 1867, 2225, 5084-5089, 5105-5107, 5115, 12306-12307, 13792, 14233, 14237`: todas batem. No head, `bin/forge-check` andou (+28 a +59 linhas; ex.: `previo_dos_checks` em 1895, `gravar = not previo` em 14292); `bin/forge-fechar`, `bin/forge_pareceres.py` e `hooks/parecer.py` não mudaram desde a base lida e as linhas citadas (143, 351, 1346, 1776, 1800, 1825, 1859, 2820-2821, 3027; 168, 171, 173; 916) batem no head. O PR já avisa que as linhas se reconferem em cada corte.
- Conteúdo: cada ataque traz sonda, esperado, legítimo e corte; os mutantes mínimos por corte casam com as linhas das tabelas (um teste de comportamento por mutante, sem teste de texto da fonte). O R5.1 pede tipo próprio levantado depois das conferências de fork e de repositório, e não casamento de texto (AR-3): é a forma certa para o corte. O R6.5 (rc 3 só para o `ausente`) diverge do desenho e o documento já manda a divergência para ADR com as duas posições, se o arquiteto mantiver o desenho; não cabe decidir aqui.
- Regras com ID e práticas de leitura (`docs/engineering/praticas.md`): R-NEUTRO sem termo de projeto; R-REVIEW e R-SEGURANCA citados sem cópia. Critério de reversão vazio no PR: aceitável, o PR não traz decisão nem mecanismo, só a lista de ataques.

## Achados
- A1 (recomendado) docs/security/ameacas/v049-g2-r5-r7a.md:24 · R5.1 diz que o caso de dois PRs nem chega a rodar pela ordem; falso: `len(prs) != 1` vem antes do head (bin/forge_pareceres.py:166). Manter a sonda (c) contra o mutante "toda Recusa vira aviso", corrigindo a justificativa.

## Parecer
Aprovado. A lista é completa para abrir os cortes R5, R6 e R7a, com citações exatas na base declarada. O A1 é texto de justificativa (a sonda e o esperado do R5.1(c) continuam certos) e segue como cartão depois do merge, sem devolver.
