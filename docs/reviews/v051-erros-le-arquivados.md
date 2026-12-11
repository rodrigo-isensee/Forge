---
tipo: review
contrato: 1
pedido: v051
branch: melhoria/v051-erros-le-arquivados
commit: a4f832e1b4420b1d5fbf75e95d608e70b62d4fea
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v051 (E2.3, PR 1404, E2.1)

## Achados
- A1 (bloqueante) tests/mutantes/v048-forge-erros-8.json:29 · o diff troca arq.stem por pedido na linha da chave (bin/forge_erros.py:82) e o `de` do M52 ficou fora da fonte; CI vermelho na parte 6/10 (ConferirTodas). Alinhe o `de` para `chave = f"{FORA_DO_NOME.sub("?", pedido)}@` e o `para` no mesmo commit.
- A2 (recomendado) bin/forge_erros.py:33 · o contrato com o E2.2 exige o cabeçalho `## Histórico` dentro do arquivado (sem ele, o arquivo é lido e não conta erro nenhum, sem motivo); diga isso no comentário e o E2.2 traga teste de ida e volta com erros_dos_pedidos.

## Sondas
- S1 · grep -cF 'chave = f"{FORA_DO_NOME.sub("?", arq.stem)}@' bin/forge_erros.py no a4f832e1 · espera: 1 (âncora do M52) · obtido: 0 (na base 34899e71: 1)

## Parecer
Reprovado por A1. A lógica do E2.1 está certa e enxuta: `erros_dos_pedidos` lê `docs/pedidos/*.md` e `docs/pedidos/arquivo/*.md` pelo mesmo `ler(arq)`, com o teto padrão; o `TETO` (bin/forge_erros.py:20, 1_000_000) não mudou (nenhuma linha `TETO =` no diff contra o Base-sha). A chave do arquivado `<id>-historico-<n>` vira a do `<id>` pelo `DO_ARQUIVO`, e o motivo do ilegível ganha o prefixo `arquivo/`. Os três testes novos cobrem a contagem com a chave de origem, o acima do teto e o exatamente no teto.

- mutantes: `bin/forge-mutante tests/mutantes/v051.json --processos 1` no a4f832e1 (spec 9ee3a8d9): M1 morreu (:67), M2 morreu (:69), M3 morreu (:71). A primeira tentativa foi recusada pela carga (load1/nproc 1.00, teto 0.75); a rodada seguiu quando a carga baixou.
- ci: a4f832e1b4420b1d5fbf75e95d608e70b62d4fea vermelho: `suíte (python 3.12, parte 6/10)` falhou (run 48768903624, job 149927843879), `test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes`: `['tests/mutantes/v048-forge-erros-8.json: M52'] != []`; a parte 9/10 ainda estava pendente na leitura.
- tamanho: 11 linhas de código em bin/forge_erros.py (8 a mais, 3 a menos), dentro do H1.
- contrato com o E2.2: o nome `docs/pedidos/arquivo/<id>-historico-<n>.md` está no comentário do `DO_ARQUIVO` e na docstring de `PedidosArquivados`; a exigência do cabeçalho `## Histórico` dentro do arquivo só aparece nos testes (A2).

Na volta: corrigir o A1 no spec v048-forge-erros-8.json e reenviar; a revalidação lê só o delta.
