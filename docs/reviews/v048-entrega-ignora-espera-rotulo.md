---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-ignora-espera-rotulo
commit: 9a6e0de9ec22a0c848a8e30ebf2314e87d2d6891
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.875, PR 1086)

Etapa E14.949, 1.ª rodada, só o diff contra a develop (Base-sha 641b539e).

- ci: 9a6e0de9ec22a0c848a8e30ebf2314e87d2d6891 verde

## Parecer
Aprovado. O diff faz os dois consertos da linha E14.875 do pedido, nada além disso.

1. `FORA_DA_ENTREGA` (bin/forge-check:11224) ganha `catraca (espera rótulo)`, com o mesmo nome de contexto que o `.github/workflows/espera.yml:54` grava. Só a `prova_do_ci` usa a lista; o `checks_do_head` e o `ci_verde_no_head` chamam `checks_ruins` sem `fora`, então o merge continua exigindo todos os checks. O `catraca` exato já estava em `CHECKS_FORA_DA_LINHA_DO_CI`, então a regra não fica mais frouxa do que já era. O teste novo também prova que `checks_ruins` sem a lista continua acusando o status pendente.
2. `conferida_da_branch` (bin/forge-check:4833) reaproveita `entregas_conferidas`, `e_ancestral` e `ja_na_base`, sem regra paralela. A recusa no `gerar --volta` (bin/forge-check:5045) devolve rc 1 e não gera nada. Na falha, fecha: um sha desconhecido ou um Base-sha `PREENCHER` não contam como conferida. O subTest cobre três casos: nenhuma conferida, conferida de outra branch e conferida já na base. Cada guarda tem um mutante próprio (M2, M3, M4).
3. A mudança de comportamento na base do dono sem conferida (o teste renomeado para `..._sem_conferida_nao_gera_volta`) segue a decisão do dono de 30/11 na linha E14.875. A asserção de que o `entrega` aceita o Base-sha continua no teste. A mudança vem declarada no título do PR (`afrouxa-regra`), com o motivo.
4. O helper de fixture `conferida` (tests/test_volta_por_delta.py) grava a linha só quando não há nenhuma, então um teste que grava a sua decide sozinho. O falso não é mais frouxo que o script.
5. Tamanho: 14 linhas de código em bin/forge-check, dentro do H1. Commit único, em Conventional Commits, com o fragmento em `changelog.d/`.

Verificado nesta revisão, sem rodar a suíte inteira (G3): os testes afetados `test_forge_pronto.ProvaDoCi`, `test_brief_volta_selada` e `test_conferencia_base_dono.VoltaComABaseDoDono` dão 28 OK. `bin/forge-mutante` na spec do pedido mata M1 a M4, e na spec `v048-entrega-ignora-espera-parecer.json` mata M1 e M2. `--cobertura --base 641b539e` mostra as linhas 4835 e 5045 cobertas. No CI do head, todos os checks estão verdes, exceto `catraca` e os status de espera `bateria (espera parecer)` e `catraca (espera rótulo)`, que aguardam o parecer ou o rótulo.
