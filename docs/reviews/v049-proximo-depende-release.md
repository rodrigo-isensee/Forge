---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-proximo-depende-release
commit: 369840837c29c82e6e27a8dd7036155c2ec52871
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049, PR 1332 (E1.1024, lote 103 item A1)

Intervalo `545340c1..36984083`, um commit (`fix(proximo)`): `bin/forge-check` (7 linhas de código), `tests/test_proximo.py` (classe `ProximoDependeDaRelease`, 6 testes), `tests/mutantes/v049-proximo-depende-release.json` (M1 a M3) e o fragmento `changelog.d/v049-proximo-depende-release.md`. Dentro do teto H1.

## Achados
- A1 (recomendado) bin/forge-check:9738 · A decisão "origem = primeiro ID do `Depende de:`" só está no comentário e no teste; nenhum documento que cria o pedido `release-<versão>` manda pôr a origem em primeiro. Registrar a convenção onde a marca nasce (ex.: docs/promocao-integrador.md) ou no texto-modelo do pedido.
- A2 (recomendado) tests/test_proximo.py:552 · Troca fora do escopo: `IMPLEMENTAR =` virou `IMPLEMENTAR ="` (espaço removido, sem efeito). Desfazer na próxima mudança do arquivo.

## Sondas

## Parecer
**Aprovado** no head `36984083`.

- **Faz o que o cartão pede (E1.1015).** Só a marca `release-<n>.<n>.<n>` (por `RELEASE_COMO_PEDIDO.fullmatch`, a mesma regex que `problema_do_pedido` já usa) alivia a origem; as colunas aceitas (`PUXADAS_DA_MARCA`) são exatamente as cinco do cartão, comparadas sem acento por `pedido_em_coluna`. Outras dependências e pedido comum seguem com `("pronto",)`. A mensagem do bloqueio não mudou.
- **Decisão do autor: origem = primeiro ID do `Depende de:`.** Aceito. `dependencias_do_texto` devolve lista na ordem do texto, então `next(iter(depende), None)` é determinístico; `nenhum` e vazio dão `None` sem exceção (teste `test_marca_sem_dependencia_nao_quebra`). Nos pedidos de marca que li em `docs/pedidos/`, a dependência é uma só ou a origem vem primeiro. O risco é baixo: se a ordem estiver errada, a dependência aliviada ainda precisa de cartão já puxado (Em andamento a Pronto), e a origem verdadeira segue exigindo Pronto, que é o comportamento anterior, mais estrito. Não dá para derivar a origem de outra fonte sem um mecanismo novo. Falta registrar a convenção (A1).
- **Testes.** Os 6 cobrem os dois lados: origem puxada em cada coluna, com o título que leva o WIP; pedido comum; origem sem cartão, em Entrada, Pronto para fazer ou Bloqueado; duas dependências; cinco nomes parecidos com a marca; marca sem dependência. Rodei `python3 -m unittest tests.test_proximo.ProximoDependeDaRelease` com `FORGE_SUITE_PROCS=1`: `Ran 6 tests ... OK`.
- **Mutantes.** `bin/forge-mutante --processos 1 tests/mutantes/v049-proximo-depende-release.json`: os três mutantes morreram: o do `fullmatch` (`bin/forge-check:9738`), o do `d == origem` (`:9740`) e o da coluna Em andamento em `PUXADAS_DA_MARCA` (`:9318`). `--cobertura --base 545340c1`: as duas guardas do diff (9738 e 9740) estão cobertas por mutante declarado; rc=0.
- **Regras.** R-NEUTRO: nenhum termo de projeto. O teste com subprocesso usa `-I` e um ambiente limpo (`AMBIENTE`). `bin/forge-check` é protegido: a catraca pede o rótulo do dono, e este parecer não o substitui (R-CONFORMIDADE).
- **Commits.** Um commit em Conventional Commits, em português, com o ID da etapa.

- ci: 369840837c29c82e6e27a8dd7036155c2ec52871 verde
