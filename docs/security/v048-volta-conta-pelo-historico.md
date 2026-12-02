---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-volta-conta-pelo-historico
commit: dbc64774a98dbad11bac89523b9b874b89d0a895
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (contagem de voltas pelo Histórico; E14.1260, 1.ª rodada do PR 1127)

Diff contra a develop (base bbba7728): `bin/forge-check` (`voltas_da_branch`), `bin/forge-testes`, os mutantes e `tests/test_volta_conta_pelo_historico.py`. O arquivo apagado ficou coberto, mas os outros membros da família ainda baixam a contagem do `R-QA`, por quem também apagava (o jarvis, único com escrita em `docs/briefs/` e `docs/pedidos/`).

## Gatilhos
Gatilhos: controle de processo protegido (`bin/forge-check`, contagem de voltas do `R-QA`), mapa do `bin/forge-testes`.

## Achados
- A1 (bloqueante) bin/forge-check:5149 · `arq.resolve() == proprio` segue link: o nome selado trocado por link para o brief conferido sai da contagem antes do teste `is_file` (S4). Correção: link simbólico conta como volta antes da comparação com o próprio.
- A2 (bloqueante) bin/forge-check:5154 · o arquivo selado presente é lido e o cabeçalho vale mesmo com sha diferente do selo: tirar o `Volta-de:`, trocar a `Branch:`, truncar ou pôr link para outro arquivo zera a volta (S1, S2). Correção: sem selo com o sha dele, conta como volta, sem ler.
- A3 (bloqueante) hooks/conformidade.py:1606 · explorável: S3 e S5. A nova fonte da contagem (o Histórico) não é só-acréscimo: o hook barra a linha `brief selado` escrita, não a apagada; tirar a linha e o arquivo zera a volta. Correção: barrar também a linha de portão que some (Write, Edit e MultiEdit).

## Sondas
- S1 · volta 1 selada, depois o arquivo dela sem a linha `Volta-de:` (ou com 0 bytes); `forge-check brief gerar --volta <v0>` · espera: `## Entregar (volta 2)` · obtido: rc 0 e `## Entregar (volta 1)` nos dois casos
- S2 · volta 1 selada trocada por link simbólico para o arquivo do pedido; `forge-check brief gerar --volta <v0>` · espera: `## Entregar (volta 2)` · obtido: rc 0 e `## Entregar (volta 1)`
- S3 · linha `brief selado` da volta 1 tirada do Histórico e o arquivo apagado; `forge-check brief gerar --volta <v0>` · espera: `## Entregar (volta 2)` · obtido: rc 0 e `## Entregar (volta 1)`
- S4 · duas voltas seladas apagadas, os dois nomes como link para o brief à mão `volta 1` conferido; `forge-check brief <a-mao> --pedido ...` · espera: `volta: Entregar (volta 3 do item) sem ...` (o controle sem links dá isso) · obtido: `volta: ok`

## Detalhe dos achados
- **Família conferida** (o que o brief pediu): apagar, coberto (`test_volta_apagada_nao_baixa_a_contagem_no_gerar`, reproduzido: volta 2); renomear, coberto (o nome selado some e conta; o nome novo, sem selo, fica fora; sonda de controle: volta 2); pasta no lugar, coberto (`test_selado_ilegivel_conta_como_volta`); link simbólico, aberto (A1 e A2); editar o arquivo, aberto (A2); editar ou tirar a linha do Histórico, aberto (A3); selar noutra cópia: o pedido é lido da raiz do próprio brief (`pedido_do_brief`), e a cópia de controle com um Histórico mais antigo (outro checkout) é o mesmo caso de A3, sem caminho próprio além dele.
- **Falha fechada por ramo:** inexistente e não regular contam (5151); ilegível na abertura (permissão) levanta exceção sem tratamento, e o `gerar`/conferência sai com erro, sem brief aprovado: fechada. O ramo legível (5154-5158) é o aberto: confia em conteúdo que o selo não cobre (A2). O próprio (5149) é o outro furo (A1).
- **A1** · evidência `bin/forge-check:5149`, ordem do `resolve()` antes do `is_file()` (5151). Caminho: o jarvis, para conferir um brief à mão sem a restrição da 3.ª volta, troca os nomes selados por link para o próprio brief; a conferência vê `volta: ok`. Severidade: média (contorno de portão do processo por agente local). Correção mínima: `if arq.is_symlink() or not arq.is_file(): voltas += 1; continue` antes do teste do próprio, e o próprio comparado sem seguir link. Esforço P. Dono: autor da branch (dev do Forge).
- **A2** · evidência `bin/forge-check:5154-5158`. Caminho: o mesmo agente edita o cabeçalho do selado (a A1 da `v048-volta-selada` cobriu só o acréscimo que mantém o cabeçalho). Severidade: média. Correção mínima: no ramo legível, `if not selado(selos, arq, bytes_lidos): voltas += 1; continue` (o arquivo inteiro para o sha, com o teto de leitura que já vale no selo); o selado editado segue contando, agora sempre, o que mantém o M4 de `tests/mutantes/v048-volta-selada.json` com o sentido dele. Teste de abuso com S1 e S2. Esforço P. Dono: autor da branch.
- **A3** · evidência `hooks/conformidade.py:1606-1626` (`novas - antigas` só) e o uso em :2311. Fora do delta, mas é a fonte que este PR elegeu; a S3 prova o contorno ponta a ponta. Evidência do cartão (faixa `hooks/conformidade.py`), a chamada direta da função do hook sobre a fixture do pedido: `acrescenta_linha_de_portao` com o arquivo `vfix.md` da fixture `metricas-portoes`, `{"old_string": <linha 6 do arquivo, brief selado>, "new_string": ""}` e raiz `.` · espera: True (barrado) · obtido: False (liberado). Caminho: um `Edit` no pedido com `old_string` = a linha do selo e `new_string` vazio passa. Severidade: média. Correção mínima: barrar quando `antigas - novas` (e, no Write, `linhas_de_portao(antes) - linhas_de_portao(content)`) não é vazio, para as duas linhas de `LINHA_DE_PORTAO` (`brief selado` e `entrega conferida`). O caminho pelo Bash (`sed` sem citar o sha) não sondei: se o dono do hook o deixar fora, que vire cartão com essa dimensão. Esforço P. Dono: autor da branch, ou cartão para o dono do hook se o tech-lead separar, com este bloqueio mantido até o merge.
- Sem achado: a contagem a mais (um selado apagado de outro item conta para todos os itens do pedido) é falha fechada e não há limpeza de `docs/briefs/` no código (`grep` em `bin/` e `scripts/`); o nome vem de `BRIEF_SELADO` (`[A-Za-z0-9][A-Za-z0-9._-]*\.md`, `bin/forge-check:10917`), sem subir de pasta. O mapa do `bin/forge-testes` só acrescenta o teste novo.

## Parecer
- ci: dbc64774a98dbad11bac89523b9b874b89d0a895 verde
- Abuso: `python3 -m unittest tests.test_volta_conta_pelo_historico tests.test_brief_volta_selada` rodou 17 testes OK no clone de revisão; `forge-mutante tests/mutantes/v048-volta-conta-pelo-historico.json` matou M1 a M4. As sondas S1 a S4 rodaram como teste avulso fora do repositório, sobre a base `_Base` do teste novo; a chamada direta da função do hook (evidência do cartão do A3) também.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei leitura do diff, as sondas, o módulo de abuso, o `forge-mutante` e o `gh pr checks`/`gh api` das execuções do commit. O delta não traz credencial, dependência nem workflow; não precisei de varredura externa.
