---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-espera-amarela
commit: 0567d10f30a5618e521bff5e313b927ad75f13b8
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (PR 1041, espera amarela pela B2, volta 4, E14.671)

Revalidação (H3, R-REVIEW). Li só o delta que `forge-check parecer delta docs/reviews/v048-espera-amarela.md` aponta, de c1d83214 até 0567d10f: `.github/workflows/espera.yml`, `tests/test_espera_amarela.py` e as três specs `tests/mutantes/v048-espera-amarela*.json`.

Situação dos achados da rodada anterior:
- **A1 resolvido.** O gatilho agora tem `labeled, unlabeled, edited` (espera.yml:16), os mesmos tipos do catraca.yml. Nesses eventos só conta o run de Catraca com `created_at >= updated_at` do PR (espera.yml:56 e :60), então o run velho não regrava `pending`. A perna CI sai sem gravar nada (espera.yml:57). Há teste do fluxo no mesmo head (`tests/test_espera_amarela.py:114`) e um mutante por guarda (E17 a E20, todos mortos).
- **A2 fora desta branch.** Por decisão técnica, o achado sobre `bin/forge-check:2383` vai a um PR próprio, na faixa `bin/forge-check`, e não reprova este. **O merge deste PR depende daquele:** sem ele, o PQ-3 dos briefs (`gh pr checks` rc=0) fica impossível em todo PR que espera parecer. O próprio head prova isso: rc=8 só pelos dois status de espera.
- **A3 resolvido.** As specs estão separadas em 8, 8 e 4 mutantes. `bin/forge-mutante --cobertura --base 3eba0ce4` sai 0.
- **A4 continua recomendado.** É a palavra do dono sobre o check run verde ao lado do amarelo. Vira cartão.

## Achados
- A4 (recomendado) docs/protecao-de-branch.md:31 · O check run verde `catraca (espera rótulo)` (e `bateria (espera parecer)`) ao lado do status amarelo contraria o "nunca verde" da ordem do dono de 29/11 21:05; o limite está documentado, aceitá-lo cabe ao dono (R-DECISAO)
- A5 (bloqueante) .github/workflows/espera.yml:19 · Grupo `espera-<PR>` com cancel-in-progress: o `edited`/`labeled` novo (:16) cancela o run do opened/synchronize, cuja perna CI espera uns 20 min o agregador; o run novo sai sem esperar (:57) e o `bateria (espera parecer)` amarelo nunca é gravado

## Sondas
- S3 · grep -n -A2 '^concurrency' .github/workflows/espera.yml; sed -n 57p · espera: um evento de rótulo ou edição não cancela a espera do CI do mesmo head · obtido: group: espera-${{ github.event.pull_request.number }}, cancel-in-progress: true; :57 sai 0 na perna CI com ACAO labeled/unlabeled/edited

## Ferramentas citadas
- ci: 0567d10f30a5618e521bff5e313b927ad75f13b8 verde. Os runs CI 46340139227, Catraca 46340139182, Espera 46340139140 e Obsoletas 46340139152 saíram `completed success`, com suíte 1/5 a 5/5, passos, verificações longas, pareceres, instalação e catraca (conferência) em pass. Pendentes ficam só os status `bateria (espera parecer)` (gravado às 02:30:48Z, depois do agregador) e `catraca (espera rótulo)`, que esperam o parecer e o rótulo. O `gh pr checks 1041` sai 8 só por eles (ver A2).
- testes do arquivo mudado e o de custo: `python3 -m unittest tests.test_espera_amarela tests.test_textos_ci_custo` deu 21 testes OK.
- catraca local (`tests/catraca.py --base 09792e28a0000c994ecedd9788c933d5090367d3`) pede o rótulo `afrouxa-regra` pela mudança em `.github/workflows/espera.yml` (R-CONFORMIDADE). É justamente o evento `labeled` que dispara A5 neste PR.
- mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v048-espera-amarela-3.json` matou E17 a E20, e `--cobertura --base 3eba0ce4` saiu 0.

## Parecer
Reprovado, por um defeito novo que este delta introduz. A1 e A3 estão resolvidos com teste e mutante. A2 sai para um PR próprio, e este merge depende dele.

**A5 · espera.yml:19 · bloqueia.** A linha `concurrency` já existia. O defeito nasce da troca de gatilho do delta (:16): antes, só um push novo cancelava a espera, e aí cancelar era o certo, porque o head mudava. Agora o `edited` (corpo do PR, inclusive o `gh pr edit` do fluxo) e o `labeled` do mesmo head também cancelam o run inteiro, a perna CI incluída. Essa perna espera o agregador `bateria (espera parecer)`, que só sai depois da suíte, uns 10 a 20 min. O run do evento novo não recompõe a perna CI: :57 sai 0 de propósito, porque o CI não reroda. O resultado no head é o check run `bateria (espera parecer)` verde, sem o status amarelo ao lado. É exatamente o verde que a ordem do dono de 29/11 21:05 proíbe. O gatilho é comum: o parecer anterior pediu para atualizar o corpo deste PR, e o rótulo do dono é obrigatório aqui.

Sugestão: separar o grupo de concorrência pela classe do evento. Os eventos do head (opened, synchronize, reopened) ficam num grupo, rótulo e edição em outro. Assim o push novo segue cancelando a espera velha, e o rótulo não mata a perna CI. Um caminho é `group: espera-${{ github.event.pull_request.number }}-${{ contains(fromJSON('["labeled","unlabeled","edited"]'), github.event.action) && 'rotulo' || 'head' }}`. Faltam também a fixação no teste de desenho e um mutante para a linha do grupo.

Os commits estão limpos, e o tamanho fica dentro do H1.
