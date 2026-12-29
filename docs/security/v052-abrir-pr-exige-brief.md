---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-exige-brief
commit: c0b2b3f697ac788f53f09ec20689dba26f90785b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, abertura de PR exige o brief (E900.874)

Revalidação: o A1 está fechado e o delta não traz achado novo.

- ci: c0b2b3f697ac788f53f09ec20689dba26f90785b verde

Gatilhos: ferramenta de controle do fluxo de PR

afrouxamento real: nenhum; o delta só acrescenta casos de recusa. Os textos esperados nos testes mudaram com a mensagem e seguem com igualdade exata.

## Achados

## Sondas

## Detalhe dos achados
**Histórico**
- Rodada 1 (E900.865), no commit 04668d84069c3799c21abd5d2d9f14f9a79505d5: reprovado, com o A1 bloqueante, provado pelas sondas S1 e S2. O texto dela está no git, em 52fb1564b.
- Rodada 2 (E900.874), esta: lido só o delta de bebf574e1 a c0b2b3f69; no domínio, só `bin/forge-abrir-pr`.

**A1 fechado** (corrigido em c0b2b3f69)
- Cada brief passa pela leitura protegida que já existia (`bin/forge-abrir-pr:276`, `_ler_regular` em `bin/forge-check:6959`): não segue link, não espera, confere o tipo pelo descritor e tem teto. O que ela não lê vira dúvida, que recusa.
- A pasta de briefs que é link também recusa, mesmo com o destino ausente (`bin/forge-abrir-pr:264`).
- S1 e S2 refeitas pelos testes da branch, com prazo de 60 s e teto de 1 GiB: `test_s1_entrada_especial_sem_escritor_recusa_no_prazo` e `test_s2_link_recusa_no_prazo_sem_ler_o_destino`. As duas recusam com a dúvida esperada e sem chamar a criação do PR. Os casos do teto e da pasta têm teste próprio; os quatro rodaram em cerca de 1 s.

**Pasta `docs` que é link, declarada pelo autor: não reabre o A1**
- Ela ainda é seguida, mas cada arquivo passa pela mesma leitura protegida, então não há espera nem leitura sem fim.
- Apontar `docs` para um lugar sem briefs equivale a não ter a pasta, o que já era possível; as outras raízes de brief seguem consultadas.
- Conferido por leitura do código, não por execução: a sonda local foi barrada por um hook e não foi refeita por outro meio.

**Legítimos:** na pasta real de briefs não há link, arquivo especial nem arquivo acima do teto, logo a regra nova não recusa nenhum brief existente ali.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados: `tests/test_abrir_pr_exige_brief.py` (16) e `tests/test_forge_abrir_pr.py` (77), verdes. Suíte e mutação: as do CI.
