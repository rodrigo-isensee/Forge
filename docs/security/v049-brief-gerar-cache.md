---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-gerar-cache
commit: f2d326ee571f52fe741014d5511fc732cc9979e6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (BRIEF-GERAR-LENTO PR-B, cache e frescor do `brief gerar`, PR 1491, E1.2200)

Gatilhos: controle do Forge (`bin/forge-check`, `brief gerar`, guarda K-166 de uma delegação por etapa).

- ci: f2d326ee571f52fe741014d5511fc732cc9979e6 verde
- CI do head (`gh pr checks 1491`, run do head f2d326ee): suíte 10/10, bateria (pareceres, passos, verificações longas, suíte verde), instalação, mutação das duas specs do diff, teto de pulados, catraca (conferência) verdes; pendentes só "bateria (espera parecer)" e "catraca (espera rótulo)".
- rodado aqui: `tests.test_trilha_forge_check` (16 OK), `tests.test_brief_cache_modulo` (19 OK) e a sonda abaixo, no head e na base `b5e825e7`.

## Leitura
Diff `b5e825e7...f2d326ee`: `bin/forge-check` (+34/-9), testes, specs de mutantes, fragmento do changelog. Conferi os requisitos que o parecer do PR-A (`docs/security/v049-brief-cache-modulo.md`) deixou para este PR:
1. **Chave e valor do mesmo dado:** a chave (`bin/forge-check:11770`) e o `historico` passado ao `etapas_conferidas` saem do mesmo `pedido_txt`; o valor guardado é `frozenset` (imutável). Mas o `etapas_conferidas` também lê os arquivos de brief do `brief selado` e as refs da `Branch:`, fora da chave: ver A1.
2. **`muda` igual ao que confere:** `ENTREGA_CONFERIDA.match` (`:11988`), a mesma regex que confere no `etapas_conferidas`. A linha `brief selado` sozinha não confere: entra como pendente e só conta com uma `entrega conferida` depois dela; selo novo no fim não cobre conferida anterior, e selo inserido no meio muda o começo do Histórico e recalcula tudo. Correto.
3. **Memo de módulo (T5):** o `Contexto` nasce em `cmd_brief_gerar` (`:11955`) e morre com a chamada; o único outro uso é o `Contexto()` novo quando `montar_brief` vem sem contexto (`:11771`). Os hooks não guardam estado entre usos.
4. **Arquivamento sem descartar:** o `arquivar_etapas_fechadas` reescreve o pedido; o conteúdo novo muda o sha256 da chave e o segundo `montar_brief` recalcula. O `## Histórico` não muda no arquivamento, então o instantâneo `antes` segue prefixo válido; se mudasse (`arquivar-historico` concorrente, edição à mão), `linhas_novas` devolve None e tudo se recalcula. Sem achado.
5. **Instantâneo do frescor:** `antes` é lido antes de montar (`:11955`); leitura que falha dá `[]`, e o frescor recalcula se houver qualquer `entrega conferida` (falha fechada). Linha nova entre a leitura do `montar_brief` e a releitura do frescor é vista (teste T6). Corrida entre o frescor e o `gravar_brief` segue como na base, menor que antes.

## Achados
- A1 (recomendado) bin/forge-check:11988 · não explorável: só um ator local com escrita no brief selado ou nas refs da cópia, sem ganho. Cache e frescor não releem brief e refs: brief selado mudado entre destinos de um lote grava etapa já conferida (S1), a base recusa. Correção: no frescor, com `cobres`, recalcular sempre.

## Sondas

## Detalhe dos achados
**A1.** Evidência: a chave em `bin/forge-check:11770` cobre só o pedido; o atalho do frescor em `bin/forge_check_brief_cache.py:71` (acionado por `bin/forge-check:11986-11988`) devolve vazio sem recalcular quando nenhuma linha nova do Histórico é `entrega conferida`. O `etapas_conferidas` (`bin/forge-check:9530`) depende também do conteúdo de cada brief selado (`Cobre:`, `Branch:`, lidos sem conferir o sha256 do selo nesse caminho) e das refs local e do origin da branch. Sonda S1 (informativa, comportamento): repositório temporário, pedido com `brief selado` de um brief com `Cobre: E1.2` e `entrega conferida <head>`; `brief gerar --gravar --cobre E1.1` com dois destinos e o brief mudado para `Cobre: E1.1` depois do 1º `montar_brief`. Head: rc 0, dois briefs gravados, com as conferidas finais `{E1.1}`. Base: rc 1, recusado (K-166). Caminho de ataque: nenhum realista; quem edita um brief selado ou move uma ref na cópia do gerador já contorna a guarda por outros meios, e a janela é a da duração do lote. O mesmo vale na base depois do último `montar_brief`: o PR desloca a janela para o primeiro, não cria a classe. Severidade: baixa. Correção mínima: em `cmd_brief_gerar`, quando `cobres` não é vazio, recalcular `etapas_conferidas` com o Histórico relido (sem o atalho `muda`); o custo fica em duas contas por chamada em vez de N. Esforço P. Dono: o autor do PR (dev do `forge-check`). Teste: a S1 como caso de `FrescorDoGerar`, com o `etapas_conferidas` real.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, os testes do PR e a sonda S1 em script da biblioteca padrão, rodada no head e na base num diretório temporário, sem rede. Varredor de segredos, SAST e auditoria de dependências ausentes no PATH (não instalados); o diff não toca dependência, workflow nem segredo.
