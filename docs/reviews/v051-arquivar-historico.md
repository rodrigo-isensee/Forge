---
tipo: review
contrato: 1
pedido: v051
branch: melhoria/v051-arquivar-historico
commit: 837237bd302135ff4dce64718a4816feabc102f1
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v051-arquivar-historico

Etapa E2.7 (brief `v051-tech-lead-5`), PR 1405 no head 837237bd, contra o Base-sha da7ae52b. Revisão por instância que não é a autora, em cópia própria (`forge-copia clone --revisao`).

## CI
`gh pr checks 1405` no 837237bd: `suíte (python 3.12, parte 3/10)` **fail** (run 48817690912, job 150098030746); partes 2, 7 e 8 ainda pendentes na leitura; as demais verdes. Falha lida no log: `test_forge.SaidaSanitizada.test_todo_valor_de_caminho_numa_fstring_passa_pelo_sanitizador` acusa as três f-strings novas com caminho cru (linhas 9552, 9566 e 9571). Sem CI verde no head, não há linha `ci:` verde neste parecer.

## Conferido
- Tamanho (H1): 80 linhas de código (`bin/forge-check` +78, `bin/forge-testes` +2 −2), um comportamento; dentro do teto.
- Linhas protegidas: `linha_protegida_do_hook` lê o `LINHA_PROTEGIDA` de `hooks/conformidade.py` (fonte única) e falha fechado sem ele. Numa cópia do `v049.md` real (1195545 bytes), `--ate '2026-12-10 23:59'` moveu 1960 linhas: as 2427 protegidas seguem no pedido (multiconjunto igual, zero no arquivo) e nenhuma linha sumiu (pedido + arquivo = original). O pedido ficou com 479644 bytes, abaixo do teto.
- Ordem da escrita: sob `flock` do pedido, o arquivo recebe as linhas com `write`, `flush` e `fsync` antes de o pedido ser regravado; arquivo novo a cada vez (`<id>-historico-<n>.md`, n livre), sem acrescentar a um existente.
- TETO: `bin/forge_erros.py` fora do diff; `TETO, TETO_DO_HISTORICO = 1_000_000, 8_000_000` (linha 20) intacto; o arquivo acima dele é recusado antes de qualquer escrita (decisão do dono de 2026-12-11 12:30 respeitada).
- Testes do item: `python3 -m unittest tests.test_arquivar_historico`: 14 testes, OK.
- Mutantes M4 a M19 (`tests/mutantes/v051-2.json` e `v051-3.json`): o `forge-mutante --processos 1` recusou por carga (load1/nproc 1.00 no teto 0.75, nada executado). Apliquei cada um à mão, numa cópia da árvore sem `.git`, com a troca `de`→`para` (âncora única conferida) e os testes declarados: os 16 morreram (M4 a M19).

## Linhas que o forge-check lê e que saem
O filtro move toda linha com marca de data até `--ate` que não casa `LINHA_PROTEGIDA`. O `forge-check` lê no `## Histórico` do pedido (e não no arquivo; só o `forge_erros` lê o arquivo, E2.1) várias formas que não são protegidas. Contagem nos 609 pedidos da raiz, linhas com marca fora de `LINHA_PROTEGIDA`:
- `E<n> entregue` (`etapa_entregue_na_linha`, estado do `proximo` e do `arquivar_etapas_fechadas`): 1349 linhas em 167 pedidos. Efeito provado (S1, S2): a etapa entregue volta a `não verificável` e o `passo` do `proximo` aponta de novo para ela, o que manda refazer trabalho entregue. É o próprio fixture do teste: `- 2026-01-02: E1.1 entregue.` sai com a E1.1 ainda em `## Etapas`.
- `DECISÃO TÉCNICA` (volta: `recomendação ... sem DECISÃO TÉCNICA no Histórico`): 697 linhas em 142 pedidos; efeito: recusa da volta (falha fechada, atrito).
- `conferida <sha40>` fora da forma com hora (`CONFERIDA`, base do delta): 115 linhas em 43 pedidos, incluídas `- AAAA-MM-DD: entrega conferida` só com data; efeito: a base do delta recua (mais a revisar).
- `base do delta fixada pelo dono` (77, 12 pedidos) e `patch do dono aplicado` (18, 3 pedidos): a base recua e a isenção do patch some no `pr` (mais estrito).
- `parecer conferido` só com data (6, 1 pedido): `ultimos_do_historico` deixa de ver o P, e o `conferidos_fora_da_ref` acusa menos arquivo na volta (o único efeito que afrouxa; pequeno).

O defeito que bloqueia é o primeiro; os outros cabem no mesmo conserto se o autor escolher manter no pedido as linhas que o `forge-check` lê (ou recusar quando uma linha que sai fecha etapa ainda em `## Etapas`).

## Achados
- A1 (bloqueante) bin/forge-check:9552 · CI vermelho no head: test_forge.SaidaSanitizada acusa caminho cru nas f-strings das linhas 9552, 9566 e 9571 ({arq.stem}, {arq.name}, {destino.name}); passe-os por caminho_impresso ou nome_seguro, como o resto do forge-check.
- A2 (bloqueante) bin/forge-check:9543 · move `E<n> entregue` de etapa ainda em ## Etapas: o proximo volta a dá-la como não verificável e aponta o passo para ela (S1; no v049, 97 entregues viram 30, S2). Mantenha no pedido essas linhas ou recuse quando a linha fecha etapa aberta.
- A3 (recomendado) bin/forge-check:9568 · o pedido é regravado no lugar (seek, write, truncate), não por arquivo temporário e rename; uma queda no meio deixa o pedido truncado com as protegidas. Mesmo padrão do arquivar_etapas_fechadas (9501); vira cartão.

## Sondas
- S1 · pedido com E1.1 e E1.2 em ## Etapas e Histórico `- 2026-01-01 09:00: E1.1 entregue (dev-x): feito.`; proximo ex --etapa E1.1, arquivar-historico ex --ate '2026-01-02 00:00', proximo de novo · espera: E1.1 entregue e passo E1.2 · obtido: E1.1 não verificável e passo E1.1
- S2 · cópia do docs/pedidos/v049.md em raiz própria; proximo v049, arquivar-historico v049 --ate '2026-12-10 23:59', proximo v049 · espera: 97 entregues ou com PR mesclado nas duas leituras · obtido: 97 antes, 30 depois

## Parecer
Reprovado. A mecânica pedida está correta e bem guardada (protegidas preservadas, arquivo gravado e sincronizado antes de o pedido perder linhas, TETO intacto, 16 mutantes mortos à mão), mas há dois bloqueantes: o CI do head está vermelho por caminho cru nas saídas novas (A1, provado pelo próprio CI) e o arquivamento apaga do pedido o registro de entrega das etapas abertas, o que faz o `proximo` mandar refazê-las (A2, provado por S1 e S2, contrário ao "Histórico fechado" do E2.2). A3 é recomendado e vira cartão depois do merge.
