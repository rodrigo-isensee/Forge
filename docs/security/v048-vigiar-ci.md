---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-vigiar-ci
commit: c759c2488f940e6e7f23ad915d564f22c7f0f9e7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (O6 PR-2, vigia do CI), volta 1 (E14.223)

Delta lido (`forge-check parecer delta`, `a27039a7..c759c248`): no domínio, `bin/forge-vigiar-ci` e `skills/esperar-estado/envio-longo.md`; fora dele, `tests/test_vigiar_ci.py` e os mutantes `tests/mutantes/v048-vigiar-ci*.json`, lidos só para conferir os testes dos achados. A 1ª rodada está no git (`615579bd`).

Achados anteriores:
- A1 (bloqueante): corrigido. `veredito` devolve pendente quando falta no rollup um exigido (`bin/forge-vigiar-ci:61`); padrão `bateria` e `catraca`, cada um também com o nome de espera (`:25`, `:60`). Sondas repetidas na CLI com gh falso: S1 (rollup `[]` e chave ausente) e S2 (só `cancela runs obsoletos do PR`) seguem esperando e só dão `fim=verde` na 2ª leitura, com os exigidos. Testes `test_rollup_vazio_ou_ausente_segue_esperando`, `test_rollup_sem_os_exigidos_segue_esperando`; `test_agregadores_do_vigia_sao_os_dos_workflows` prende `ESPERA` aos nomes de `ci.yml` e `catraca.yml`. Nome de espera pendente segura a espera (só o agregador base é dispensado, `:63`); `bateria (pareceres)` reprovado sai `fim=vermelho` (decisão do autor, coerente com o lado seguro).
- A2 (recomendado): corrigido. Estado fora de OPEN/MERGED/CLOSED sai `fim=erro` e 2, com o estado escapado (`:53-54`); teste `test_estado_desconhecido_sai_com_erro_2`, inclusive com `DRAFT\nfim=verde` numa linha só.
- A3 (recomendado): corrigido. `escapar` (`:45-47`) troca todo não imprimível por `\uXXXX`; sondado com `\n`, `\r`, U+0085 e U+2028 no nome: saída numa linha só, começando por `fim=vermelho: `, rc 1. Teste `test_nome_de_check_com_controle_sai_escapado`.

`--exige` (novo): o valor nunca chega ao gh (a lista de argumentos do gh é fixa, `:32`, só com o alvo validado); só muda quais nomes precisam estar no rollup. Sondado com `--exige ci` (espera o `ci` aparecer) e `--exige=--repo=x/y` (nenhuma opção injetada; espera sem fim, pois o nome nunca aparece). Trocar os padrões é escolha explícita de quem chama, documentada para CI de projeto (`envio-longo.md`); sem caminho de ataque.

Testes: os 17 de `tests/test_vigiar_ci.py` rodados aqui, OK.

CI do Revisar-sha (PR 991, head `c759c248`): verde. As 5 partes da suíte (python 3.12), instalação, teto de pulados, `bateria (espera parecer)`, `catraca` e `catraca (conferência)` passaram (`gh pr checks 991`). O próprio vigia, rodado deste head sobre o PR 991, esperou a suíte e saiu `fim=verde` (0) só depois dela.

Gatilhos: comando em `bin/` com argv passado ao gh e veredito sobre resposta remota usado para seguir o fluxo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas locais com gh falso (sem rede) e leitura do PR 991 por `gh pr checks`; varredura de segredos e de workflow fora do escopo (o delta não toca workflow nem configuração).
