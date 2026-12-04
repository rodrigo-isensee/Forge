---
tipo: review
contrato: 1
pedido: release-0.48.8
branch: melhoria/v049-marca-0488
commit: 8439c9a53488bdf70fb869fc240da66179146822
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: release-0.48.8, marca da 0.48.8 e leva contra a main (E2.5, revalidação)

Esta é a 2.ª rodada. O parecer da 1.ª rodada valia para o deb70e04. Depois dele, a marca recebeu o merge da `develop` 829e6f41 (e397f417), que trouxe os PRs #1168, #1171, #1172 e #1174, e o `release --anexar` 8439c9a5, que pôs os fragmentos deles no `[0.48.8]`. Revisei o `Revisar-sha` 8439c9a5 do PR #1173 num clone de revisão só meu (`~/.forge-contrib/wt/release-0488-r3-tech-lead`, feito pelo `forge-copia clone --revisao --origem /workspaces/Forge`).

Delta lido: `forge-check parecer delta docs/reviews/release-0-48-8.md` cobre o intervalo deb70e04..8439c9a5, sem o que veio da base. No domínio do review, ele aponta só o `CHANGELOG.md` (+4 linhas no `### Corrigido` do `[0.48.8]`) e dá `revalida: sim` pelo fragmento `v049-copia-caminho-real.md`. Como a leva contra a main é o objeto deste parecer, li também o que os quatro PRs trazem, no `git diff deb70e04 8439c9a5`: 38 arquivos, com 1.266 inserções e 38 remoções. O resto da leva (os 21 itens da 1.ª rodada) não mudou e vale o que a 1.ª rodada registrou.

## CI
- ci: 8439c9a53488bdf70fb869fc240da66179146822 verde

`gh pr checks 1173` dá rc 0. O CI 47283552376 e a Catraca 47283622557 têm `headSha` 8439c9a5, evento `pull_request` e conclusão `success`. Todos os checks do PR passam:
- a suíte, partes 1/10 a 10/10 (python 3.12);
- a bateria: passos, verificações longas, python 3.14, pareceres e "suíte verde, falta parecer";
- a instalação de ponta a ponta (python 3.14);
- o teto de pulados e a árvore já provada na develop;
- a catraca e a catraca (conferência).

Os jobs de push na develop e a cobertura informativa aparecem `skipping`, como em todo PR. Não rodei a suíte.

## O que mudou desde o deb70e04
- **Base:** `git log --first-parent 85961e95^2..829e6f41` mostra só 4 merges: #1168, #1172, #1171 e #1174, todos `MERGED` com base `develop`. A `origin/develop` segue em 829e6f41, e a marca não está atrás dela.
- **Fragmentos:** o 8439c9a5 apaga os 4 fragmentos e acrescenta 4 linhas ao `### Corrigido` do `[0.48.8]` (linhas 29 a 32). As 4 linhas são iguais aos 4 textos apagados (`diff` das duas listas ordenadas, sem diferença). Contra a main, o `CHANGELOG.md` só ganha linhas, e `changelog.d/` fica só com o `README.md`. Isso resolve o A2 da 1.ª rodada: a develop foi anexada e o parecer, revalidado.
- **Versão:** os dois manifestos seguem em 0.48.8; o delta não os toca.
- **Pareceres por item:** cada um dos 4 PRs tem review, QA e segurança `aprovado`, com a `branch:` dele:
  - #1168: commit 25b2518a;
  - #1171: commit 5613cd81;
  - #1172: commit 53755760;
  - #1174: commit 4383d34a.
- **Código:** `bin/forge-copia` (#1168), `hooks/conformidade.py` (#1171) e os `pronto.md` das stacks python e node-react (#1172 e #1174).
  - No `hooks/conformidade.py`, que é arquivo protegido, `acrescenta_linha_de_portao` e `remove_linha_protegida` passam a ler o caminho real por `realpath_pela_pasta`, como o `checar_escrita`. A guarda que já existia vale para mais caminhos: aperta.
  - Nos `pronto.md`, o pronto rápido lê o `git diff` com `-c core.quotePath=false`. O primeiro `git diff` segue barrando pelo `set -e`.
  - O falso do git em `tests/test_prepush_k152.py` passou a achar `diff` em qualquer posição dos argumentos. Ele segue o comando novo (`git -c ... diff`) e não é mais frouxo que ele.
- **Mutantes e testes:** 4 declarações antigas mudam: `v0479-limpeza-fim-item` (8), `v048-historico-sem-remover-selo-2` (8), `v048-prepush-local-so-o-que-mudou` (5) e `v048-pronto-falha-fechado` (8). Cada uma tem o mesmo número de mutantes que na main (conferi com `json.load`). Entram 5 specs novas. Nenhum `def test_` sai no delta.

## Leva contra a main (8439c9a5)
- **PRs:** são 25: os 20 merges de primeiro pai da 1.ª rodada, o #1170 e os 4 acima. É a tabela do corpo do #1173, sem item faltando nem sobrando. Contra a main, o diff soma 224 arquivos, com 10.431 inserções e 284 remoções.
- **Regras e invariantes:** contra a main, nada muda em `tests/config.json`, `tests/fixtures/metricas-texto.json`, `docs/regras/`, `agents/`, `.claude/CLAUDE.md` e `.githooks/` (stat vazio). Os arquivos protegidos tocados são os da 1.ª rodada, mais o `hooks/conformidade.py` do #1171, descrito acima.
- **Mutantes antigos:** 26 declarações antigas mudam e nenhuma sai, todas com o número de mutantes da main. Entram 37 specs novas.
- **Testes removidos:** sai 1 `def test_` e entram 203. O que sai é o `test_exige_troca_os_checks_exigidos` do #1165, trocado pelo `test_exige_soma_aos_do_ruleset`, mais estrito (1.ª rodada).

## Regras afrouxadas desde a 0.48.7 (para o PR homolog → main)
Li os rótulos dos 25 merges com `gh pr list --state merged --base develop`. Quinze têm `afrouxa-regra`, exatamente os 15 da tabela "Regras afrouxadas" do corpo do #1173. São os 14 da 1.ª rodada, mais o #1171. Os dez sem rótulo aparecem com `-` na tabela da leva: #1143, #1147, #1154, #1157, #1162, #1163, #1165, #1168, #1172 e #1174. As duas fontes de decisão (`docs/pedidos/release-0.48.8.md` e `v049.md`) não têm linha DECISÃO DO DONO, então a decisão de cada afrouxamento é o rótulo, que só o dono aplica.

| PR | Afrouxa de fato | Regra / alcance (conferido no diff) | Decisão | Destaque no título |
|---|---|---|---|---|
| #1164 | sim | `bin/forge-check brief gerar --volta` (R-PROVA na volta). Sem `entrega conferida` da branch, a volta nasce também do parecer `reprovado` da mesma branch quando ele é o último `parecer conferido` do Histórico (`reprovado_conferido_no_head`). O merge segue exigindo a entrega conferida do head | rótulo do dono; nenhuma linha DECISÃO DO DONO na fonte | sim |
| #1160 | não, contra a main | `catraca.yml` ganha o gatilho `ready_for_review` (dois jobs leves). O C1 do vigia nasce nesta leva (#1152), já com a exceção da catraca | rótulo do dono | não |
| #1166 | não | nome do agregador em espera; `espera.yml` com o mesmo contexto, permissões e gatilhos | rótulo do dono | não |
| #1156 | não | `forge-check pr` junta numa linha os shas ilegíveis; o veredito não muda | rótulo do dono | não |
| #1161 | não | `hooks/conformidade.py`: trava nova do registro de autoria; aperta | rótulo do dono | não |
| #1167 | não | a autorização lê o CRLF do parecer como LF | rótulo do dono | não |
| #1169 | não | `hooks/agentes.py`: reserva vencida de outro namespace de PID conta como morta | rótulo do dono | não |
| #1158 | não | `brief gerar --volta` mede o tamanho a cada volta; nenhuma recusa sai | rótulo do dono | não |
| #1153 | não | `forge-check`: perguntas ao git em lote, mesmo resultado | rótulo do dono | não |
| #1155 | não | hook `pesado`: a fila vira fila de verdade; aperta | rótulo do dono | não |
| #1148 | não | hook novo `medir-maquina`, só anotação | rótulo do dono | não |
| #1150 | não | `versoes_que_citam` lê cada blob uma vez, mesmo resultado | rótulo do dono | não |
| #1152 | não | controle novo `bin/forge-vigia` | rótulo do dono | não |
| #1170 | não | o status do autor só vale com o parecer conferido; aperta | rótulo do dono | não |
| #1171 | não | `hooks/conformidade.py`: a guarda da linha protegida do Histórico lê o caminho real (barra dupla, `./`, `../`, link); aperta | rótulo do dono | não |

Só o #1164 afrouxa de fato, e ele traz o destaque no título. O corpo do #1173 agora lhe dá "afrouxa", com o contrapeso do merge, o que resolve o A1 da 1.ª rodada. O #1171 traz `Rótulo: sem afrouxamento real (catraca)` no corpo, e a leitura do diff confirma. A marca #1173 não afrouxa nada.

## Parecer
Aprovado.
- Os 4 fragmentos novos entraram no `[0.48.8]` com o texto exato e saíram de `changelog.d/`. As versões seguem em 0.48.8.
- A leva contra a main tem os 25 itens esperados, cada um com os pareceres da classe aprovados.
- Nenhuma invariante, regra com ID, mutante ou declaração sai.
- Dos 15 PRs rotulados, só o #1164 afrouxa, com destaque no título.
- O CI do head 8439c9a5 está todo verde.
- Os dois recomendados da 1.ª rodada estão resolvidos. Esta rodada não tem achado novo.
