---
tipo: engenharia
contrato: 1
pedido: v048
etapa: E14.242
branch: melhoria/v048-desenho-m2
base: a25d07abb9cfad269a439d2a9addc957d5d4b762
autor: tech-lead
data: 2026-11-29
---
# Desenho: os 4 cartões do relatório 2 de métricas (v048 E14.242)

Propósito: cortar em PRs de um comportamento os cartões M2-REFILA-POR-TEMPO, M2-MOVER-VARIOS, M2-REGISTRO-RITMO-DIA e M2-CAIXA-DECISOES (ordem do dono de 2026-11-28 21:44, pedido v048), com arquivos, teste vermelho na base, mutantes, tamanho e ordem. Público: o Jarvis (briefs) e os autores. Revisão: 2026-11-29. Lido sobre a `origin/develop` em `a25d07ab`.

Fora deste desenho: M2-PAPEL-APOS-REINICIO (defeito, "reproduzir antes do brief") e os cartões O1 a O7, que vêm antes (cartões M2: "depois dos 7").

## Fonte e limite da leitura
O relatório 2 não está anexado ao pedido nem ao quadro: os cartões citam só `docs/pedidos/v048.md`, e a ordem do dono traz uma frase por item. O corte abaixo parte dessa frase e do código que já existe. Onde a frase admite duas leituras, o desenho diz qual escolheu e por quê; o Jarvis confere com o relatório antes do brief (é a única pendência de produto).

## Regras de todo PR daqui
- Um comportamento, até 150 linhas de código (fora testes e docs); estimativas abaixo.
- Teste de comportamento do ramo de falha para cada guarda; teste com subprocesso limpa o ambiente e chama Python com `-I`.
- Um mutante por linha de guarda em `tests/mutantes/<pedido>.json` (mais de 8: `<pedido>-2.json`).
- Fragmento `changelog.d/<branch-sem-prefixo>.md` por `bin/forge-changelog novo <tipo> "<texto>"`.
- Arquivo em PR aberto: hoje `bin/forge-check` e `bin/forge-contador` estão no #992 (promoção `develop` → `homolog`, base `homolog`); não conflita com PR para a `develop`, mas a regra do dono (13:26, "dois PRs abertos não mexem no mesmo arquivo") manda conferir com `forge-check sobreposicao` na hora do brief. `hooks/pesado.py` está nas branches PR2 e PR3 do O7.
- Arquivo travado: `bin/forge-check` está em `PROTEGIDOS` (`tests/catraca.py:48`): o PR espera o rótulo, que na `develop` o time aplica com as três revisões aprovadas no head (decisão do dono de 2026-11-29 05:37). `hooks/` e `bin/` são `SENSIVEIS`: parecer de segurança obrigatório. Nenhum arquivo daqui é do dono (nada em `.githooks/`, `.github/`, `.claude/settings.json`).

## M2-CAIXA-DECISOES: PR-C1 `forge-check decisoes --abertas`
**Leitura:** a caixa única já existe como função, `cmd_abertas` em `bin/forge_dono.py:607` (perguntas abertas de todos os pedidos mais o painel "Aguardando o dono" do KANBAN.md, por peso irreversível > dinheiro > escopo), mas só o `status` a usa, e só para contar (`bin/forge_estado.py:171`). O docstring do módulo diz "o registro no forge-check (`decisoes --abertas`) vem depois, em outra entrega" (`bin/forge_dono.py:17`). Falta só a porta.

- **Comportamento único:** `forge-check decisoes --abertas` imprime as linhas `aberta: <peso> | <pedido> | <hora> | <pergunta> | recomendada: <...>` e `abertas: total=N` (ou `Não há decisão sua pendente`) e sai com o rc de `cmd_abertas` (1 só para `docs/pedidos` por link).
- **Arquivos:** `bin/forge-check` (argumento `--abertas` no parser `decisoes`, linha ~11554, e o despacho antes do `cmd_decisoes`, linha ~11970; linha de uso no topo); `tests/test_forge_dono.py` (classe nova `CaixaDeDecisoes`, por subprocesso do `bin/forge-check`); `tests/mutantes/v048-caixa-decisoes.json`; `changelog.d/v048-caixa-decisoes.md`.
- **Teste vermelho na base:** `test_abertas_lista_a_pergunta_do_pedido_e_o_painel`: raiz temporária com um pedido com `PERGUNTA AO DONO (2026-11-28 10:00): ... irreversível` e um cartão no painel; espera rc 0 e as duas linhas `aberta:` na ordem do peso. Na base: rc 2, `unrecognized arguments: --abertas`.
- **Guardas e mutantes (2):** M1 `--abertas` junto de `acao`, `--resposta` ou `--sem-cartao` é erro de uso (mutante: a condição vira `False`; teste: `decisoes registrar --abertas` sai 2 sem listar). M2 o rc de `cmd_abertas` chega à saída (mutante: `return 0`; teste: `docs/pedidos` por link sai 1).
- **Tamanho:** ~12 linhas. **Travado:** sim (`bin/forge-check`). **PR aberto:** `bin/forge-check` no #992.
- **Docs:** a linha de uso do `forge-check` e o ponteiro em `skills/falar-com-o-dono/SKILL.md` ("o que espera o dono: `forge-check decisoes --abertas`"), no mesmo PR.

## M2-MOVER-VARIOS: PR-M1 `forge-check movimento A B C --de X --para Y`
**Leitura:** `cmd_movimento` (`bin/forge-check:5710`) move um cartão por chamada; o parser tem `cartao` posicional único (`bin/forge-check:11679`).

- **Comportamento único:** o movimento aceita vários cartões; valida todos antes de gravar (coluna, atributos, a entrada em Bloqueado do K170 para cada um) e, se um falha, nada é gravado e a saída diz qual; senão grava uma linha do histórico por cartão, na ordem dada, e move cada um no KANBAN.md. `--titulo` e `--pedido` com mais de um cartão é erro de uso (são de um cartão só).
- **Arquivos:** `bin/forge-check` (`nargs="+"` no parser; `cmd_movimento` separa `validar_movimento` de `gravar_movimento` e o despacho percorre a lista; o rc 2 do K170 fica); `tests/test_sobreposicao_quadro.py` ou `tests/test_forge.py` (onde mora o teste do movimento hoje; o autor escolhe o que já tem a raiz de quadro pronta) com a classe `MovimentoDeVarios`; `tests/mutantes/v048-mover-varios.json`; `changelog.d/v048-mover-varios.md`.
- **Teste vermelho na base:** `test_dois_cartoes_gravam_duas_linhas_e_movem_os_dois`: quadro com A e B em "Pronto para fazer"; `movimento A B --de "Pronto para fazer" --para "Em andamento"`; espera rc 0, duas linhas no `historico.md` e os dois na seção nova. Na base: rc 2, `unrecognized arguments: B`.
- **Guardas e mutantes (5):** M1 valida todos antes do primeiro `acrescentar_ao_arquivo` (mutante: grava dentro do laço de validação; teste: A válido e B com `--de Bloqueado` sem entrada sai 2 e o histórico fica igual, byte a byte). M2 cartão repetido na lista é recusado (mutante: condição `False`; teste: `movimento A A` sai 1 sem gravar). M3 teto de cartões por chamada, `TETO_DO_MOVIMENTO_EM_LOTE = 20` (cada cartão lê transcrições em `custo_do_movimento`; mutante: `>` vira `>=` no limite; teste com 21). M4 `--titulo`/`--pedido` com mais de um cartão sai 1 (mutante: `False`). M5 o rc 2 do K170 continua 2 no lote (mutante: `return 1`).
- **Tamanho:** ~45 linhas. **Travado:** sim (`bin/forge-check`). **PR aberto:** `bin/forge-check` no #992; mesmo arquivo do PR-C1: mesmo autor, depois do C1 mesclado (diretriz 33).
- **Docs:** linha de uso do `forge-check` e o exemplo do movimento em lote em `skills/kanban-scrum/movimento.md`.

## M2-REGISTRO-RITMO-DIA: PR-D1 `forge-contador --por-dia`
**Leitura escolhida:** "ritmo" é o ritmo diário da diretriz 32 (`skills/trabalho-em-paralelo/ritmo-e-corte.md`): itens que entram na `develop` por dia. Hoje há contagem por versão (`bin/forge-contador`, `entregues`), vazão por semana ISO (`forge-check dora`, `bin/forge_dora.py:92`) e itens prontos por dia no Histórico dos pedidos (`forge-check metricas --por dia`), mas nenhuma conta do que de fato chegou à `develop` em cada dia, com a data e os PRs. Leitura descartada: o `forge ritmo` (econômico, equilibrado, acelerado), que não tem "por dia". Se o relatório disser a outra, o PR muda de arquivo (`bin/forge-ritmo` grava a troca com data), mantendo o mesmo tamanho.

- **Comportamento único:** `forge-contador --por-dia [--desde AAAA-MM-DD]` lista, da REF que o contador já resolve (develop do GitHub, `bin/forge-contador:34`), os merges de primeira linha desde a última marca (ou desde `--desde`), agrupados pela data do committer no fuso da máquina: `dia: 2026-11-28 itens=7 prs=#969,#971,...` e a linha `ritmo: N dias, mediana M itens/dia`. Merge sem `#n` no assunto não conta e sai em `fora: <sha7> <assunto>` (o mesmo `PR` regex de `entregues`).
- **Arquivos:** `bin/forge-contador`; `tests/test_forge_contador.py` (classe `RitmoPorDia`, repositório git temporário com `GIT_COMMITTER_DATE` em dois dias); `tests/mutantes/v048-ritmo-dia.json`; `changelog.d/v048-ritmo-dia.md`; a linha do `ritmo-e-corte.md` que manda a mensagem da manhã ler o `--por-dia`.
- **Teste vermelho na base:** `test_dois_dias_dao_duas_linhas_com_os_prs`: três merges `(#1)`, `(#2)` num dia e `(#3)` no seguinte; espera `dia: ... itens=2 prs=#1,#2` e `dia: ... itens=1 prs=#3`. Na base: rc 2 do argparse, `unrecognized arguments: --por-dia`.
- **Guardas e mutantes (3):** M1 assunto sem `#n` vai para `fora:` e não conta (mutante: tira o `not`; teste com um merge sem número). M2 `--desde` depois de hoje ou ilegível sai 2 (mutante: condição `False`). M3 data do commit ilegível sai 2 com o sha, nunca 0 (mutante: `continue`; teste com `%cI` falso por `git` de mentira com o nome exato do subcomando).
- **Tamanho:** ~35 linhas. **Travado:** não. **PR aberto:** `bin/forge-contador` no #992; e o cartão CONTADOR-DEVELOP-DESATUALIZADA (aguardando o dono) mexe no mesmo arquivo: se ele reabrir, vai ao mesmo autor, um depois do outro.
- **Dono do cartão:** `agile-coach` usa a saída na retro e na mensagem da manhã; o código vai a um autor de `bin/` (o agile-coach não implementa).

## M2-REFILA-POR-TEMPO: PR-R1 a vez guardada de quem caiu por tempo
**Leitura:** em `esperar_a_vez` (`hooks/pesado.py:448`), quem passa do teto `ESPERA_S` é recusado com a posição e a senha é apagada no `finally` (`hooks/pesado.py:476`); ao repetir, entra no fim da fila com um `time_ns` novo e perde o lugar para quem chegou depois. "Recolocar na fila" é a repetição voltar ao lugar que tinha.

- **Comportamento único:** recusado por tempo, o hook grava em `~/.forge/maquina/pesado.chegadas.json` (pelo `_maquina`, sem seguir link) a chegada da senha, com a chave (projeto e branch) e a sessão; a próxima entrada na fila da mesma sessão e branch, dentro de `2 × ESPERA_S`, reaproveita essa chegada no nome da senha e volta à posição de antes. Pegar a vez ou passar a validade apaga a marca. Nada muda para quem não caiu por tempo, nem para a sessão órfã (PROCESSO-ORFAO), que não grava marca.
- **Arquivos:** `hooks/pesado.py` (`entrar_na_fila` recebe a chegada; `esperar_a_vez` grava a marca só no ramo do teto e a apaga no `gravar_a_vez`); `tests/test_pesado_refila.py` (novo; pasta da máquina temporária, `ESPERA_S` curto por `FORGE_PESADO_ESPERA_S` e `FORGE_MAQUINA`, como `tests/test_pesado_v046.py:183`); `tests/mutantes/v048-refila-por-tempo.json`; `changelog.d/v048-refila-por-tempo.md`.
- **Teste vermelho na base:** `test_quem_caiu_por_tempo_volta_na_frente_de_quem_chegou_depois`: senha S1 recusada por tempo; S2 de outra sessão entra; S1 repete; espera `fila_viva` com S1 antes de S2. Na base: S1 depois de S2.
- **Guardas e mutantes (5):** M1 marca só no ramo do teto (mutante: grava também no ramo órfão; teste: sessão que acabou não deixa marca). M2 validade `agora - em <= VALIDADE` (mutante: `<=` vira `>`; teste com a marca vencida, que entra no fim). M3 a marca é da mesma sessão e branch (mutante: `!=` vira `==`; teste: outra sessão não herda o lugar). M4 marca apagada ao pegar a vez (mutante: tira o apagar; teste: a segunda tarefa da sessão entra no fim). M5 arquivo de marcas por link ou ilegível vale como sem marca, nunca exceção (mutante: `raise`; teste com link).
- **Tamanho:** ~40 linhas. **Travado:** não está em `PROTEGIDOS`, mas `hooks/` é `SENSIVEIS`: segurança lista antes os ataques (O3: "em trava de segurança, o security-engineer lista antes os ataques"): furar a fila forjando a marca, marca de outra sessão, link no arquivo, crescimento sem teto do JSON. **PR aberto:** `hooks/pesado.py` nas branches PR2 e PR3 do O7.
- **Reavaliar antes do brief:** o O7 ("semáforo que espera e nunca falha") pode tirar a recusa por tempo; se, mesclado o PR3 do O7, nenhum caminho do `pesado` recusar mais por tempo, o cartão fecha como coberto pelo O7, com o `git grep` da recusa como prova.

## Ordem dos PRs
1. **PR-D1** (`bin/forge-contador`): não travado, sem dependência dos O; pode abrir assim que a promoção #992 sair e o CONTADOR-DEVELOP-DESATUALIZADA estiver decidido.
2. **PR-C1** (`bin/forge-check`, ~12 linhas): depois dos PRs dos O que tocam `bin/forge-check` (O2 PR4, O3, O4).
3. **PR-M1** (`bin/forge-check`): mesmo autor do C1, depois do C1 mesclado.
4. **PR-R1** (`hooks/pesado.py`): depois do PR3 do O7 e da reavaliação acima; ataques da segurança antes do código.

C1 e M1 juntos dariam ~57 linhas, dentro do teto, mas são dois comportamentos: a ordem do dono pede um PR pequeno cada, então seguem separados e em série no mesmo arquivo.
