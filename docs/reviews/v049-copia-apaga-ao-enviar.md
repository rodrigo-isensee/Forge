---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-ao-enviar
commit: f24be112e63baed6e04a6fb25cf49609bd89e360
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3051, PR 1615, corte A1 de COPIA-APAGA-AO-ENVIAR)

Escopo lido: o diff `c59d4c9b...f24be112` (`bin/forge-copia`, `tests/test_forge_copia_varrer.py` classe `Entregues`, 6 specs novas e 7 realinhadas em `tests/mutantes/`, fragmento em `changelog.d/`) contra o desenho `docs/arquitetura/copia-apaga-ao-enviar.md` (corte A1, passos 1 a 10). Rodada 1: lista completa.

## Achados
- A1 (recomendado) bin/forge-copia:823 · o ls-remote do --entregues aceita GIT_ALLOW_PROTOCOL com file, e o desenho (passo 5) pede só https e ssh; o file serve ao remoto nu local dos testes. Sem gatilho hoje (origin do principal é forja remota); sugestão: o teste injeta o protocolo, o código fica em https:ssh
- A2 (recomendado) bin/forge-copia:1224 · o varrer comum lista a .soltar.jsonl como entrada (sai `fica ... não é uma cópia git`), e o desenho (passo 3) a tira da listagem como o .lixo; inócuo neste corte, vale fechar junto do corte A2, que passa a gravar a fila
- A3 (recomendado) bin/forge-copia:816 · a linha da fila não confere head sha40 minúsculo nem dev e ino inteiros, como o passo 3 do desenho pede; sem efeito hoje (a comparação exata com o HEAD e o lstat barra), mas a forma fica mais frouxa que o contrato escrito

## Sondas

## Parecer
Aprovado. O corte faz o que o item pede, nem mais: só os nomes da fila, lida pelo fd sem seguir link, até 64 KiB e 7 dias, com a linha mais nova de cada nome; inode da linha antes da conferência e de novo no `.lixo/`; HEAD da linha na conferência, antes do rename e pela sombra; `ls-remote --heads origin` do principal com ambiente positivo, `start_new_session` e `killpg` no teto, saída por lista positiva, sem `gh` (vale GitLab); `branches_vigentes` e `/proc` relidos dentro da trava, depois do ls-remote; recusa com `SANDBOX_RUNTIME`, estado por link, estado que cruza o `allowWrite` e config do principal onde o sandbox escreve; registro `entregue` com `tentativa` antes do rename e `apagada` depois do `rmtree`. O caminho de `--apagar` e `--enviadas` fica igual (parâmetros novos com padrão que reproduz o anterior; `registrar` sem `pedido` grava a mesma linha). A1e (refs `refs/worktree/` e `refs/bisect/`) entra também no `--enviadas`, o que só aperta.

**Afrouxamento: sim, real**, só no caminho `--entregues`: saem as travas "sem PR aberto" e "uso há menos de 60 min" do `varrer --enviadas`, trocadas por HEAD e inode da linha, agente relido e `/proc`. Coberto pela ordem do dono de 18/12 14:00 (desenho, "O que afrouxa"); o título do PR traz o destaque `[afrouxa-regra: ...]`. Nenhum item de `invariantes` em `tests/config.json`, da ADR 0003, do `allowWrite` nem dos `excludedCommands` muda. O rótulo `afrouxa-regra` é do dono e ainda não está no PR: o merge espera por ele (`R-DECISAO`), e não cabe a este parecer.

Checklist: regras de leitura que alcançam o diff (`R-REVIEW`, `R-NEUTRO`, `R-CUSTO`) sem violação; tamanho H1 no teto (`bin/forge-copia` 139+11 = 150 linhas, `git diff --numstat`), um comportamento, 15 arquivos dos quais 1 de código e 1 de changelog fora testes; PA-7 conferido (AR-1 e AR-2: cada guarda nova com spec e o CI de mutação verde nas 6 specs; AR-4: a classe tira `SANDBOX_RUNTIME` e os tokens do ambiente; AR-12: `tests.test_forge_mutante.ConferirTodas` verde, 12 testes). Teste novo rodado: `python3 -m unittest tests.test_forge_copia_varrer.Entregues`, 22 testes, OK. Commit único em Conventional Commits, em português.

- ci: f24be112e63baed6e04a6fb25cf49609bd89e360 verde
gh pr checks 1615 no head: suíte 10/10, mutação das 12 specs do diff, catraca e instalação verdes; só `bateria (espera parecer)` pendente.
