---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-proximo-entregue-palavra
commit: 3a4c060ee1fe6d133afeb5e146b0e36677faf479
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (E1.889, PR 1302)

Gatilhos: controle do Forge (`bin/forge-check proximo`, estado das etapas lido do `## Histórico`)

## Escopo lido
Diff `8ab7c6e9..3a4c060e`: `bin/forge-check:9357-9371` (`etapas_do_proximo`), `tests/test_proximo.py:354,429-458`, `tests/mutantes/v049-proximo-entregue-palavra.json`, `tests/mutantes/v0432-integracao-2.json` (guarda de `bin/forge-check:9368` realinhada, fora do brief original, declarada no brief v049-tech-lead-502), `changelog.d/`. Lidos também `etapa_entregue_na_linha` e as constantes dela (`bin/forge-check:9402-9418`), `etapas_fechadas` (`:9421-9429`) e o chamador do `proximo` (`:9699`).

- ci: 3a4c060ee1fe6d133afeb5e146b0e36677faf479 verde

## Conclusão
- A etapa não entregue não passa por entregue além do que já passava: a regra nova é um subconjunto estrito da antiga. Sonda diferencial (função antiga reimplementada contra `etapa_entregue_na_linha`) em 200 000 linhas geradas (id com sufixo, `E1.20`, `(E1.2)`, `E1.2.`, `_E1.2`, `entregues`, `ENTREGUE`, `Entregue?`, negação, futuro, `;`, `.md=`, travessão, `ſ`) e no corpus real de 9 978 etapas dos pedidos do repositório de controle: 0 casos em que a nova fecha o que a antiga não fechava. "E1.2 não entregue", "a ser entregue" e "entregue?" deixam de fechar (`tests/test_proximo.py:441`).
- O texto da linha não vira controle novo: a linha só pode fechar a primeira etapa dela, com `entregue` logo depois do id; o casamento é ancorado e linear (linha de 250 000 caracteres com 50 000 parênteses em 6 ms). A regra é a mesma do arquivamento (`etapas_fechadas`, `:9428`), o que tira a divergência entre o `proximo` e o arquivo.
- Linha com dois ids ("E1.1 e E1.2 entregues") não fecha nenhuma (`tests/test_proximo.py:456`). É aceitável pela segurança: o erro vai para o lado fechado (etapa entregue aparece pendente, nunca o contrário), e a entrega conferida e a branch mesclada continuam fechando. Esconde, sim, entregas reais escritas fora da forma canônica: no corpus, 619 etapas que a regra antiga dava por entregues deixam de sair assim (parte são falsos positivos antigos, como id só citado numa linha de outra entrega; parte são entregas reais: "E140.18 e E140.19 entregues", "E137.20 entregue: ... .md=aprovado", "E80.5 volta da ... entregue"). No v049, `proximo` passa de 45 para 3 etapas fechadas e o passo de E1.4 para E1.2 (dada como "feita" no Histórico, palavra que nenhuma das duas regras lê). É custo de operação, não brecha; vai como melhoria ao dono do `proximo`.
- Etapa com volta em curso: a mudança não piora. "E1.2 entregue" seguida de "E1.2 volta 2 despachada" segue entregue, como antes (a regra nunca olhou a ordem das linhas); é anterior a este PR (G1.2, vira cartão, não achado). O mesmo vale para negação antes do id ("não é verdade que E1.2 entregue" fecha), comportamento de `etapa_entregue_na_linha` já revisado no #874.
- Mutantes: o de `tests/mutantes/v049-proximo-entregue-palavra.json` (volta à palavra solta em `bin/forge-check:9368`), aplicado à mão na cópia, morre (4 de 5 testes de `ProximoEntreguePelaRegra` falham); o `de` realinhado de `tests/mutantes/v0432-integracao-2.json` é único no arquivo. `tests.test_proximo` inteiro passa no head (38 testes, `FORGE_SUITE_PROCS=1`). Testes novos sem `skip`, `expectedFailure` nem variável de ambiente que decida o que testa.
- CI do head: as 10 partes da suíte, bateria, instalação, teto de pulados e `catraca (conferência)` verdes; o `catraca` vermelho é a tentativa 1 da conferência, superada pelo run 47913126896 verde; ficam pendentes só `bateria (espera parecer)` (este) e `catraca (espera rótulo)` (o rótulo do dono, arquivo de controle).

## Sondas

## Detalhe dos achados
Sem achado de segurança neste delta. Fora do delta (G1.2, cartão): o estado `entregue` não considera volta posterior nem negação antes do id; anterior a este PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `tests.test_proximo`, o mutante do pedido aplicado e revertido na cópia, sonda diferencial e de tempo em script numa pasta temporária, `forge-check proximo v049` da base e do head lado a lado. Varredura de segredos não se aplica (diff de código do analisador, testes e JSON, sem credencial).
