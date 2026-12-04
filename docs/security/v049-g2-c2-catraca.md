---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c2-catraca
commit: 9cfda302a9e4597bea6597182d3aef707268d9de
parecer: aprovado
afrouxa: sim
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (E1.70, PR 1160, corte C2 do G2, revalidação da volta E1.66)

Gatilhos: workflow de CI em `PROTEGIDOS` (`.github/workflows/catraca.yml`), guarda de R-CUSTO (teste C1 do vigia).

- ci: 9cfda302a9e4597bea6597182d3aef707268d9de verde (CI run 47244265278 success, suíte 10/10, e2e de instalação e baterias; Catraca run 47244265136 success). Só "bateria (espera parecer)" fica pendente, à espera dos pareceres deste head.

Delta lido: `forge-check parecer delta` (1f689684..9cfda302) dá "nenhum arquivo do domínio mudou" e põe `tests/test_forge_vigia.py` e `tests/mutantes/v049-g2-c2-catraca.json` fora do domínio. Eu os reli por serem teste de controle (guarda de R-CUSTO) e por fecharem o A2. A rodada anterior está no git (commit e3a0d540).

Achados anteriores: A2 (guarda de ausência por grafia canônica) **fechado**. `tests/test_forge_vigia.py:443-444` troca o regex por `assertNotIn` de `strategy` e de `matrix` em todo o texto depois de `jobs:`. A asserção falha fechado, porque qualquer grafia da chave contém a palavra. Repeti em memória as sondas S1-S3 da rodada anterior, mais a chave explícita `? strategy`, contra as asserções novas: as cinco grafias (canônica, `"strategy":`, `'strategy':`, `strategy :`, `? strategy`) falham e o `catraca.yml` do head passa. `forge-mutante --processos 1 tests/mutantes/v049-g2-c2-catraca.json` (carga 7,83): M1 morreu (`catraca.yml:34`), M2 morreu (`catraca.yml:100`), M3 (chave entre aspas) morreu (`catraca.yml:34`).

Conferido sem achado: só uma grafia com escape dentro de aspas duplas (`"strategy":`) contornaria a busca por substring. Isso exige ofuscação deliberada num arquivo de `PROTEGIDOS`, que passa por este portão. Não há caminho de ataque realista, então fica fora (proporcionalidade). Um falso positivo futuro (a palavra num comentário) falha fechado.

## Afrouxa
`afrouxa: sim`, como nas rodadas anteriores: o C1 deixa de afirmar a ausência de `ready_for_review` no `catraca.yml`. A compensação é o teste da exceção, agora completo. O rótulo é decisão do dono (R-CONFORMIDADE, R-DECISAO).

## Riscos aceitos e ferramentas
Sem risco aceito. Rodados aqui: o forge-mutante da spec do item (carga abaixo de 8) e a repetição das sondas numa cópia das asserções em memória, sem tocar a árvore. As ferramentas de workflow e de segredos da skill não estão no PATH (lacuna). Suíte inteira não rodada aqui (ordem do dono): vale o CI do head.
