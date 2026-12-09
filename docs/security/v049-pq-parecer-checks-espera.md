---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pq-parecer-checks-espera
commit: 4625350a1f497db648c7d2dafa82e0d1554588d2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (E1.1122, PR 1353, cartão PQ-PARECER-CHECKS-DE-ESPERA)

Escopo: o diff `319b4983..4625350a`, lido numa cópia própria de revisão. Os commits de parecer de review e de QA que vêm depois desse head só tocam `docs/reviews/` e `docs/qa/`.

## Gatilhos
Gatilhos: controle do Forge (texto do PQ de CI que o `brief gerar` põe no brief de parecer, `bin/forge-check`).

## Leitura
- **O que muda.** `linha_do_ci_do_parecer` (`bin/forge-check:11242`), com PR aberto, troca `(cmd) gh pr checks <n> · espera: rc=0` por `(pr) gh pr checks <n> no head · espera: concluídos e verdes` seguido de `FORA_DA_LINHA_DO_CI` (`bin/forge-check:2509`). O fecho "check pendente ou vermelho não aprova" continua lá. As formas sem PR e sem `gh` não mudaram.
- **Nenhum portão de máquina dependia do texto antigo.** Na conferência (`conferir_provas`, `bin/forge-check:12124`), o `(cmd)` antigo nunca era reexecutado, porque `gh pr checks` está fora da lista do `scripts/reexecutar-provas.py` (resultado: "comando fora da lista permitida"). O `(pr)` novo também não reexecuta e também não reprova. O efeito na ferramenta é o mesmo. O texto antigo e o novo não aparecem em `tests/config.json` nem em `docs/regras/`.
- **O merge continua exigindo todos os checks.** `checks_do_head` (`bin/forge-check:1703`) chama `checks_ruins` sem `fora`. Assim, os três checks excluídos do PQ (`bateria (pareceres)`, `bateria` e `catraca`) e os status de espera seguem obrigatórios em pass para o merge. A exclusão vale só para a leitura do parecerista, que acontece antes do parecer e do rótulo.
- **A exclusão não esconde check de verdade.** Os três checks esperam o próprio parecer ou o rótulo do dono por construção. Os jobs que o agregador `bateria` junta (suíte 1 a 10, passos, verificações longas, teto) aparecem um a um no `gh pr checks` e continuam cobertos por "concluídos e verdes". A regra é a mesma que a `LINHA_LE_O_CI` (`bin/forge-check:11225`), o `PQ_DO_CI` (`bin/forge-check:11158`) e a linha `- ci:` do parecer já aplicavam. O PQ só passou a dizer o mesmo.

## Afrouxa regra?
Não. Nenhum check de verdade pendente ou vermelho passa a ser aprovado pelo parecer. A lista excluída é a constante `CHECKS_FORA_DA_LINHA_DO_CI`, que já estava em vigor no G3, e o merge segue exigindo todos os checks. A catraca pede o rótulo do dono porque o PR toca `bin/forge-check`, não porque algo tenha sido afrouxado. Em `bin/forge-testes`, a linha nova só acrescenta `test_pq_parecer_checks_espera` ao mapa `FORGE_CHECK`, ou seja, roda mais testes.

## Observação ao review (não é de segurança)
Os status `catraca (espera rótulo)` e `bateria (espera parecer)` ficam pendentes no sha revisado e não estão em `CHECKS_FORA_DA_LINHA_DO_CI`. Eles só estão em `FORA_DA_ENTREGA` (`bin/forge-check:12091`). Lido ao pé da letra, o PQ novo continua sem fechar por causa desses dois status. É uma falha fechada (mais estrita, não mais frouxa), por isso não entra como achado de segurança.

## Verificações
- ci: 4625350a1f497db648c7d2dafa82e0d1554588d2 verde
- Nos check-runs desse sha, estão em success as 10 partes da suíte, `bateria (passos)`, `bateria (verificações longas)`, `bateria (pareceres)`, a instalação, `catraca (conferência)` e o teto de pulados. Ficam pendentes, por desenho, só `catraca (espera rótulo)` e `bateria (espera parecer)`.
- Testes do delta, um módulo por vez, com `FORGE_SUITE_PROCS=1`: `tests.test_pq_parecer_checks_espera` (4 testes, OK) e `tests.test_pre_envio_brief` (38 testes, OK).
- Mutantes: os três de `tests/mutantes/v049-pq-parecer-checks-espera.json` morreram (`bin/forge-check:11242` e `:11243`). O de `tests/mutantes/mp1311-pre-envio-fabrica.json` que desliga o ramo com PR (`bin/forge-check:11239`) também morreu com a asserção reescrita de `tests/test_pre_envio_brief.py:113`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. A revisão foi estática, com leitura do código e testes locais. Nenhuma ferramenta de varredura se aplica a este delta, porque não há dependência, segredo nem workflow tocado.
