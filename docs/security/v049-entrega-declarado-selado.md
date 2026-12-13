---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-declarado-selado
commit: b62db5365e795f9f2b841cd50e37e3c9ee4ca167
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (E1.1772, PR 1430, PR-1 do ENTREGA-SEM-DECLARADO-VIRA-CONFIRA: X1 e X5), revalidação

Revalidação por delta no head b62db536. A rodada anterior está no git (add629c3, head 19851bda). Li `forge-check parecer delta` no intervalo 19851bda..b62db536, sem o que veio da develop. No domínio estão bin/forge-check e bin/forge-testes. Os testes e os mutantes ficam fora do domínio e só servem como evidência. O A1 está corrigido. Não há achado novo. Aprovado.

Gatilhos: controle protegido (bin/forge-check), `forge-check entrega` como controle de escopo, decisão de qual brief vale como declarado.

- ci: b62db5365e795f9f2b841cd50e37e3c9ee4ca167 verde

## Delta lido
- bin/forge-check:4203: a guarda X5 do brief achado passa a usar `base_do_brief` (bin/forge-check:4211). A tupla (Base, Base-sha) é a mesma de antes. É só refatoração.
- bin/forge-check:4205-4206 e :4224: a forma antiga passa `mesma_base=(base, base_sha)` até `escopo_das_voltas`.
- bin/forge-check:12189: um anterior só entra na união quando `base_do_brief(t) == mesma_base`. A forma `--pedido` não passa `mesma_base` (o padrão é None), então o requisito (d) do modelo de ameaças continua valendo. Uma volta legítima com outro Base-sha, depois de um merge da base, perde a união e cai em `fora`/`confira`. Isso falha para o lado seguro.
- bin/forge-testes:180: entra `test_publicar_sonda_s1`, que veio do merge da develop, na resolução de conflito que mantém os dois módulos. O arquivo existe no head.

## Achados anteriores
- A1 (recomendado, anteriores da união sem Base nem Base-sha): corrigido em bin/forge-check:12189. A sonda da rodada anterior virou o teste `test_x5_anterior_com_outro_base_sha_nao_entra_na_uniao` (rc 1, `fora`, sem a linha de anterior unido). A metade Base está em `test_x5_anterior_com_outra_base_nao_entra_na_uniao` e em `test_x5_brief_com_outra_base_e_o_mesmo_base_sha_nao_declara`. Em tests/mutantes/v049-entrega-declarado-1-2.json, três mutantes cobrem a correção: o filtro trocado por True, `mesma_base=None` e a guarda só pelo Base-sha.

Rodei no head: `python3 -m unittest tests.test_entrega_declarado_selado`, 14 testes, OK. A suíte inteira ficou com o CI: run 49084058327, headSha b62db536, completed success, instalação incluída. Pendem só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. A revisão foi estática. O delta não traz dependência nem credencial, então não rodei varredura de segredos nem de dependências.
