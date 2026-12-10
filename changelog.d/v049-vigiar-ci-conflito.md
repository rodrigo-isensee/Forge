### Corrigido
- O `forge-vigiar-ci` lê o `mergeable` do PR: em conflito (CONFLICTING), onde o GitHub não roda o CI nem mescla, sai `fim=conflito` (1) em vez de esperar para sempre ou dar o verde de um head antigo; `fim=verde` só com o PR MERGEABLE, e o UNKNOWN relê até 10 leituras e sai `fim=erro` (2) (ABRIR-PR-E-ENVIO-COM-CONFLITO-SEM-CI, corte 2).
