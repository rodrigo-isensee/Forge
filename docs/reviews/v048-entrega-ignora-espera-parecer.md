---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-ignora-espera-parecer
commit: b4e23a20b1a058d7c6a937a700c4515271032f3f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (#1076, a conferência de entrega ignora a espera de parecer, 1ª rodada, E14.876)

Primeira rodada. Li só o diff `e83f6403...b4e23a20`: 1 commit (b4e23a20) e 5 arquivos, `bin/forge-check` +5 -1, o teste novo em `tests/test_forge_pronto.py`, a spec nova `tests/mutantes/v048-entrega-ignora-espera-parecer.json`, o M2 alinhado em `tests/mutantes/v0481-g3-parte2.json` e o fragmento do changelog.

## O que li
- Requisito (E14.827) · `bin/forge-check:11214`: `FORA_DA_ENTREGA` junta `CHECKS_FORA_DA_LINHA_DO_CI` e `bateria (espera parecer)`. Só a `prova_do_ci` (`:11236`) usa a constante. Assim a conferência da entrega trata esse status como já trata `bateria (pareceres)`, `bateria` e `catraca`, que é o que a etapa pede.
- O merge continua exigindo todos os checks. `checks_do_head` e `ci_verde_no_head` chamam `checks_ruins` sem `fora`, e o diff não toca nenhuma das duas. O teste novo cobre isso: com o `checks_ruins` padrão, `/bateria (espera parecer) (pending)` ainda aparece em `ruins`.
- O filtro é por nome, então também deixa de fora o job do agregador renomeado (`ci.yml:719`). Isso não afrouxa nada. O job só recebe esse nome quando todos os `needs` saem em success, e a entrega continua exigindo os `JOBS_DO_AGREGADOR` um a um. Já valia o mesmo para o nome `bateria`.
- Guardas: 2 linhas mudadas (`bin/forge-check:11214`, que tira o status da conferência, e `:11236`, que passa a lista à chamada), com um mutante declarado para cada uma em `tests/mutantes/v048-entrega-ignora-espera-parecer.json`. Eu mesmo rodei `bin/forge-mutante` nas duas specs no b4e23a20: os dois mutantes da spec nova morreram, e os 8 de `tests/mutantes/v0481-g3-parte2.json` também. `python3 -m unittest tests.test_forge_pronto.ProvaDoCi`: 10 testes, OK.
- Sonda no PR real (`prova_do_ci` no b4e23a20): a `bateria (espera parecer)` não aparece mais. O único item que resta é `/catraca (espera rótulo) (pending)`, que é o mesmo defeito para o rótulo. Ele já tem etapa própria (E14.875, histórico 22:20) e fica fora do escopo deste item.
- Tamanho (H1): cerca de 5 linhas de código, um comportamento só. O commit segue Conventional Commits em português e cita a etapa. O fragmento em `changelog.d/` está presente e o `CHANGELOG.md` não foi tocado.
- ci: b4e23a20b1a058d7c6a937a700c4515271032f3f verde

## Parecer
Aprovado. A mudança faz o que a etapa pede, só na conferência da entrega. O merge continua barrado pelo check exigido `bateria` e pelo status de espera, e os dois mutantes da guarda morrem. O status `catraca (espera rótulo)` também barra a entrega (vi isso na sonda), mas ele já tem a etapa E14.875 na fila e não vira achado aqui.
