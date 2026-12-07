### Alterado
- forge-check brief selar: nas etapas de review, segurança e QA, a branch ausente de origin (remoto conferido pelo git ls-remote) é só local e passa com `aviso: commit:`, com a ponta local gravada no `Revisar-sha:`; sem rede e nas etapas pr e de merge segue reprovada. Afrouxa a pré-condição `commit:` da R-BRIEF (caso de abuso 8 da versao-034 E2) (SUG-SELO-BRANCH-SO-LOCAL)
