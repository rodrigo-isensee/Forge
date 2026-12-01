---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-ignora-espera-rotulo
commit: 9a6e0de9ec22a0c848a8e30ebf2314e87d2d6891
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048, entrega ignora a espera do rótulo (E14.951, PR 1086)

PR 1086, base develop 641b539e, head revisado 9a6e0de9 (um commit, E14.875). Só o diff contra a develop.

- ci: 9a6e0de9ec22a0c848a8e30ebf2314e87d2d6891 verde

## Gatilhos
Gatilhos: controle da fábrica (`bin/forge-check`, conferência da entrega e geração do brief de volta).

## O que foi conferido
- `bin/forge-check:11224` (`FORA_DA_ENTREGA` ganha `catraca (espera rótulo)`): só a `prova_do_ci` (`bin/forge-check:11246`) passa essa lista. O portão de merge (`checks_do_head`, `bin/forge-check:1638`) e o `ci_verde_no_head` chamam `checks_ruins` sem `fora`. Por isso o merge segue exigindo o status pendente e o `catraca` exigido. O agregador `catraca`, em qualquer estado, já estava fora da entrega antes deste PR (`CHECKS_FORA_DA_LINHA_DO_CI`, `bin/forge-check:2383`). Este PR não abre classe nova de check ignorado.
- A entrega sem catraca não passa. Em `.github/workflows/catraca.yml`, o nome `catraca (espera rótulo)` só aparece quando a conferência sai em success (o sufixo exige `needs.conferencia.result == 'success'`). O rc 3 da conferência quer dizer só que falta o rótulo do dono. O job `catraca (conferência)` não está na lista de fora e continua contando na entrega. Sonda (helper `prova` de `tests/test_forge_pronto.py`, com os checks verdes mais estes): `catraca (conferência)` em fail com `catraca` em fail e o status de espera pendente dá "pendente: ... Catraca/catraca (conferência) (fail)" e reprova. Com a conferência em pending, reprova do mesmo jeito. O caso novo `test_status_de_espera_do_rotulo_pendente_nao_barra_a_entrega` também prova que o `checks_ruins` sem `fora` (o do merge) lista o status pendente.
- A exclusão compara o nome exato (`c.get("name") not in fora`), sem prefixo nem substring. Um check do PR com outro nome não some por parecer com o da espera.
- `bin/forge-check:5045` (`conferida_da_branch` no `gerar --volta`): é só endurecimento. A volta é recusada (rc 1, nada gerado) quando nenhuma `entrega conferida <sha40>` do `## Histórico` é ancestral da ref e fica fora da base. A forma da linha é a estrita de `entregas_conferidas` e o sha não chega ao shell (só como argumento do git). Com erro do git, `e_ancestral` dá False, e a falha fica fechada. Os três casos (nenhuma conferida, conferida de outra branch, conferida já na base) estão em `tests/test_brief_volta_selada.py` (`VoltaSemEntregaConferida`) e passam. Rodei localmente `ProvaDoCi` e `test_brief_volta_selada`: 22 testes OK. A suíte inteira vale pelo CI acima.
- Saída: o nome da branch é impresso por `nome_seguro`. Sem segredo no diff (varredura por padrão).

## Detalhe dos achados
Sem achado no delta. Observação fora do delta (G1.2), que não segura este PR: a entrega não exige a presença de `catraca (conferência)`. Ela só reprova o job se ele estiver lido e não verde, porque os `JOBS_DO_AGREGADOR` listam só a bateria. Se o workflow da catraca não rodar no head, a entrega passa sem ela. O merge continua barrado pelo `catraca` exigido, então não há caminho de ataque até a develop. Cartão sugerido ao tech-lead: exigir `Catraca/catraca (conferência)` na prova da entrega.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas usadas: git, `gh pr checks`, unittest e varredura por padrão. O varredor de segredos dedicado não está no PATH (lacuna registrada).
