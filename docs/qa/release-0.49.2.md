---
tipo: qa
contrato: 1
pedido: release-0.49.2
branch: melhoria/v049-marca-0492
commit: c03e6b31c8e6ca0fd358cb646a73b33a07b84c94
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: release-0.49.2, a marca e a leva inteira contra a main (E2.2, PR 1304)

Escopo: `origin/main..c03e6b31` (Base-sha `85924a89`): 24 PRs da leva (23 itens da v049 mais o bump do dependabot) e a marca (E1.1: versão 0.49.2 nos dois `plugin.json` e o `CHANGELOG.md` pela junção dos fragmentos). Sem UX nem API; as obrigações são as de cada item (pedido, cartão `E1.n` e regra). Só leitura do código; testes afetados rodados um por vez com `FORGE_SUITE_PROCS=1`; sem suíte completa nem mutação local (os mutantes rodam no CI e estão nos pareceres de cada item).

## CI
- ci: c03e6b31c8e6ca0fd358cb646a73b33a07b84c94 verde
- leitura: `gh pr checks 1304` no head: bateria (passos, pareceres, python 3.14, verificações longas, suíte verde falta parecer), instalação, suíte 3.12 partes 1/10 a 10/10, teto de pulados, catraca (conferência), árvore já provada na develop, todos `pass`; os `skipping` são os jobs de push na develop. Fora `bateria (espera parecer)`, que espera este parecer e o rótulo, e `bateria` e `catraca`, que esperam o parecer.

## Critério → teste → resultado (um item por linha; fronteira protegida)
Cada item tem parecer de QA aprovado no head do próprio PR (`docs/qa/<branch>.md`, 0 bugs críticos e altos). Conferi nesses pareceres e nos arquivos da leva: o teste que cai sem o item (vermelho com `forge-testes --vermelho`, ou o mutante que morre quando o item é só declaração de mutantes ou constante) e a spec de mutantes declarada.

| Item (PR) | Teste que cai sem ele | Mutante declarado | Fronteira protegida | Resultado |
|---|---|---|---|---|
| apoio-cpu-periodo-zero (1296) | vermelho na base | `v049-apoio-cpu-periodo-zero.json` (3) | cpu.max com período 0, negativo, cota não positiva | ok |
| atualizar-porcelain (1280) | vermelho na base | `v049-atualizar-porcelain.json` (4) | renomeado, espaço, aspas, nome não UTF-8, untracked escondido | ok (A2: ramo "C" sem teste, vira cartão) |
| brief-copia-ja-criada (1272) | vermelho na base | `v049-brief-copia-ja-criada.json`, `-2` (7+7) | cópia já criada e limpa, sem mandar a -2 | ok |
| copia-limpar-seco (1290) | vermelho na base | `v049-copia-limpar-seco.json` (4) | `--seco` não apaga nem renomeia | ok (A3: clone `--detach` sem caso seco, cartão) |
| copia-varrer-seco (1291) | vermelho na base | `v049-copia-varrer-seco.json`, `-2`, `-3` (8+8+7) | nome com `-`, protegidos, link, origin de outro repo, worktree travada | ok |
| dependabot setup-node 7.2.0 (1286) | n/a (só `.github/workflows`; o CI do head, que usa a ação nova, está verde) | n/a | versão da ação | ok |
| entrega-rodada-dirigida (1288) | vermelho na base | `v049-entrega-rodada-dirigida.json` (1) | log com `base= mb=` não vale como prova inteira | ok |
| esperar-rc3-sem-limpar (1287) | vermelho na base (2 provam, 18 já passavam) | `pn5-espera-envio.json` (M2 à mão no QA do item; a spec roda no CI) | `echo "rc=$?"` com o código real; saída 3 do fechar | ok |
| fechar-espera-rotulo-para (1273) | vermelho na base | `v049-fechar-espera-rotulo-para.json` (7) | espera do rótulo sai com rc 6 e retoma | ok |
| fechar-trava-orfa (1289) | M6 morre (volta 2); l5 de grupo 24 de 24 sob carga | `v049-fechar-trava-orfa.json` (6, M1 a M6 morreram) | TERM/INT só ao pid solta a trava por PR | ok; o bug alto da volta 1 (`docs/qa/bugs/v049-fechar-wait-no-fim-trava-sob-carga.md`) está fechado no head aprovado |
| git-lido-config-neutra (1283) | vermelho na base | `v049-git-lido-config-neutra.json` (4) | `insteadOf` global não desvia o origin lido | ok |
| git-sem-filtros-neutro (1292) | vermelho na base | `v049-git-sem-filtros-neutro.json` (6) | textconv e filter.clean da cópia não rodam | ok |
| medida-codigo-link (1274) | vermelho na base | `v049-medida-codigo-link.json`, `-2` (8+4) | link em bin/ e scripts/, gitlink, qualquer extensão | ok |
| mutante-guardas-1267 (1279) | declaração de mutantes: os 2 testes passam na base, como o pedido prevê; os 2 mutantes morrem | `v049-mutante-guardas-1267.json` (2) | 2 guardas de `so_pareceres_depois` | ok |
| mutante-log-por-branch (1277) | vermelho na base | `v049-mutante-log-por-branch.json`, `-2` (8+3) | log de outra branch, link, HEAD sem branch | ok (A1 recomendado do item, cartão) |
| mutante-pareia-por-posicao (1297) | vermelho na base | `v049-mutante-pareia-por-posicao.json` (4) | condição nova sem relação antes da editada | ok |
| pesado-limiar-decisao (1266) | vermelho na base (limiar de 4 GB, 3,5 espera e 4,0 admite) | sem guarda nova (só a constante); `--cobertura` rc=0; mutação à mão na constante morre | folga de 4 GB | ok |
| pesos-conferir-rc1 (1276) | vermelho na base | `v049-pesos-conferir-rc1.json` (6) | peso fora de 2 vezes e 2 s sai 1 | ok |
| selar-premissa-aberta (1293) | vermelho na base | `v049-selar-premissa-aberta.json` (10) | pergunta aberta recusa; `afrouxa-regra` só avisa | ok |
| selar-premissa-caixa (1295) | vermelho na base (`--vermelho ae5dba10`, rc=0) | mesma spec (SPA-M1 a M10 morreram com `--base`) | etapa sem caixa; "rótulo" de negócio reprova | ok |
| selo-branch-local (1284) | vermelho na base (2 provam) | `v049-selo-branch-local.json` (M1 morreu) | branch só local sela com aviso; sem rede e etapa `pr` reprovam | ok |
| semaforo-espera-inteira (1270) | vermelho na base | `v049-semaforo-espera-inteira.json` (3) | `FORGE_SEMAFORO_ESPERA_S` não inteiro cai em 300 s | ok |
| teste-classe-antes-do-main (1282) | vermelho na 1ª rodada, mínimo de 100 arquivos | `v049-teste-classe-antes-do-main.json` (M1, M2 morreram) | def/class depois do `if __name__` | ok |
| teto-motivo-visivel (1281) | vermelho na base (3 ocorrências) | `v049-teto-motivo-visivel.json`, `-2`, `-3`, `-4` (4+8+8+4) | motivo em comentário HTML não libera o teto | ok |
| marca 0.49.2 (E1.1) | `tests.test_changelog` (102), `tests.test_conferir_release` (17), `tests.test_promocao_por_marca` (6) | n/a (sem guarda: versão e junção de fragmentos) | versão dos dois `plugin.json` igual e igual ao CHANGELOG; fragmentos apagados | ok |

Todas as specs da leva estão com 1 a 8 mutantes por arquivo (teto de 16 por spec respeitado) e as que mudaram specs antigas (`pn5-espera-envio`, `v0481-*`, `v048-*` e outras 13 em `tests/mutantes/`) não saíram do diff dos itens com parecer.

## Provas desta passada
- `python3 -m unittest tests.test_changelog`: `Ran 102 tests ... OK`.
- `python3 -m unittest tests.test_conferir_release`: `Ran 17 tests ... OK`.
- `python3 -m unittest tests.test_promocao_por_marca`: `Ran 6 tests ... OK`.
- `bin/forge-changelog conferir --base origin/main`: `arquivos da fábrica alterados: 89 | versão base: 0.49.1 | versão do PR: 0.49.2`; `PR de release (versão mudou): o changelog fechado é conferido na promoção para a main.`
- `forge-check docs --base main`: `docs: ok`. Nenhum parecer da leva (`docs/qa`, `docs/reviews`, `docs/security`) tem bloco `## Achados` com "Nenhum" como achado; os `recomendado` abertos (A1 de mutante-log-por-branch, A2 de atualizar-porcelain, A2 de copia-limpar-seco e o A2 de segurança de git-sem-filtros-neutro) vão a cartão depois do merge, como cada parecer diz.
- Vermelho antes do verde: não rerrodado por mim; a marca não traz teste novo e cada item o colou no seu parecer (acima). O teste de cada item é do próprio PR, já no head.

## Achados
- A1 (recomendado) tests/mutantes/placar.json:42 · o sem-veredito `pn6-base-recusada-M1` do placar é spec envelhecida: o teste `VoltaComABaseDoDono.test_base_do_dono_no_base_sha_passa_como_no_entrega` não existe mais (renomeado no commit 9a6e0de9, v048 E14.875), então o mutante não roda; o trecho `de` segue no `bin/forge-check:3118`. Idem em `tests/mutantes/pn6-base-recusada.json:12`. Trocar pelo teste vivo (ex.: `test_sem_conferida_o_base_sha_vale_como_a_branch_inteira`, o do pn1-desde-base-M1) e conferir que o M1 morre; cartão para a próxima versão. Anterior à leva, fora do diff.

## Veredito
Aprovado no head c03e6b31. A leva tem teste que cai sem o item e mutante declarado nos 23 itens (o bump do dependabot não tem regra de código), o CI do head está verde fora os checks que esperam este parecer, 0 bugs críticos e altos abertos e `forge-check docs --base main` passa. O A1 é pré-existente e não bloqueia.
